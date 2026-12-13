import copy
import base64
import datetime as dt
import gzip
import importlib.util
import json
import tempfile
import unittest
from unittest.mock import Mock, patch
from urllib.error import HTTPError
from pathlib import Path

spec = importlib.util.spec_from_file_location('radar', Path(__file__).with_name('sec-insider-radar.py'))
radar = importlib.util.module_from_spec(spec)
spec.loader.exec_module(radar)

XML = '''<ownershipDocument><documentType>4</documentType><issuer>
<issuerCik>0000000123</issuerCik><issuerName>Sample Corp</issuerName><issuerTradingSymbol>ABC</issuerTradingSymbol>
</issuer><reportingOwner><reportingOwnerId><rptOwnerCik>0000000456</rptOwnerCik><rptOwnerName>Example CEO</rptOwnerName>
</reportingOwnerId><reportingOwnerRelationship><isOfficer>true</isOfficer><isDirector>false</isDirector>
<officerTitle>CEO</officerTitle></reportingOwnerRelationship></reportingOwner><nonDerivativeTable>
<nonDerivativeTransaction><securityTitle><value>Common Stock</value></securityTitle>
<transactionDate><value>2026-10-05</value></transactionDate><transactionCoding><transactionCode>P</transactionCode>
<equitySwapInvolved>0</equitySwapInvolved></transactionCoding><transactionAmounts>
<transactionShares><value>20000</value></transactionShares><transactionPricePerShare><value>10</value></transactionPricePerShare>
<transactionAcquiredDisposedCode><value>A</value></transactionAcquiredDisposedCode></transactionAmounts>
<ownershipNature><directOrIndirectOwnership><value>D</value></directOrIndirectOwnership></ownershipNature>
</nonDerivativeTransaction></nonDerivativeTable></ownershipDocument>'''


def record(owner='456', accession='0000000123-26-000001'):
    payload = radar.parse_filing(XML, accession, '2026-10-05', 'edgar/data/123/' + accession + '.txt')
    payload['owners'][0]['cik'] = owner
    return dict(accession=accession, filed_date='2026-10-05', form_type='4',
        source_path='edgar/data/123/' + accession + '.txt', status='parsed', attempts=1,
        updated_at='2026-10-06T10:00:00+00:00', payload=payload)


def summary(rows):
    return radar.snapshot(rows, {'history_from': '2026-09-29', 'sales_history_from': '2026-10-05',
        'through': '2026-10-05'}, dt.date(2026, 10, 6))


def sale_record(owner='456', accession='0000000123-26-000001', after=5000):
    raw = XML.replace('<transactionCode>P', '<transactionCode>S').replace(
        '<transactionAcquiredDisposedCode><value>A', '<transactionAcquiredDisposedCode><value>D')
    if after is not None:
        raw = raw.replace('</nonDerivativeTransaction>', '<postTransactionAmounts>'
            '<sharesOwnedFollowingTransaction><value>' + str(after) + '</value>'
            '</sharesOwnedFollowingTransaction></postTransactionAmounts></nonDerivativeTransaction>')
    row = record(owner, accession)
    row['payload'] = radar.parse_filing(raw, accession, row['filed_date'], row['source_path'])
    row['payload']['owners'][0]['cik'] = owner
    return row


class IndexRecoveryTests(unittest.TestCase):
    header = 'CIK|Company Name|Form Type|Date Filed|Filename\n'
    archive = ('Last Data Received: October 7, 2026\n' + header +
               '123|Old|4|2026-10-02|edgar/data/123/0000000123-26-000001.txt\n'
               '123|Sample|4|2026-10-05|edgar/data/123/0000000123-26-000002.txt\n'
               '456|Owner|4|2026-10-05|edgar/data/456/0000000123-26-000002.txt\n'
               '123|Sample|4|2026-10-07|edgar/data/123/0000000123-26-000003.txt\n')

    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.store = radar.LocalStore(Path(directory.name) / 'history.sqlite')
        self.addCleanup(self.store.db.close)
        self.store.save_state(dict(history_from='2026-10-05', indexes=[], through=None))
        self.sec = Mock()
        self.sec.get.side_effect = self.read
        self.today = dt.date(2026, 10, 8)

    def read(self, url):
        if url.endswith('company_tickers.json'):
            return json.dumps({'0': {'cik_str': 123}, '1': {'cik_str': 456}})
        if url.endswith('index.20261005.json'):
            raise HTTPError(url, 403, 'AccessDenied', {}, None)
        if url.endswith('full-index/2026/QTR4/master.gz'):
            return self.archive
        if url.endswith('.txt'):
            return XML
        raise AssertionError('Unexpected URL: ' + url)

    def test_denied_daily_index_recovers_once_per_quarter_and_keeps_confirmed_holiday(self):
        result = radar.run(self.sec, self.store, 5000, self.today)
        self.assertEqual(self.store.state()['indexes'], ['2026-10-05', '2026-10-06', '2026-10-07'])
        self.assertEqual(result['through'], '2026-10-07')
        self.assertEqual(result['coverage'], dict(complete=True, processed=2, discovered=2))
        self.assertEqual(result['large'][0]['amount'], 400000)
        self.assertEqual(self.sec.get.call_count, 5)
        radar.run(self.sec, self.store, 5000, self.today)
        self.assertEqual(self.sec.get.call_count, 6)

    def test_daily_json_matches_quarterly_filings_and_deduplicates_owners(self):
        source = 'edgar/data/123/0000000123-26-000002.txt'
        row = dict(cik='123', dateFiled='20261005', formType='4/A', fileName=source)
        daily = json.dumps([row, dict(row, cik='456'), dict(row, formType='10-Q'),
                            dict(row, dateFiled='20261002', fileName=source.replace('000002.txt','000001.txt'))])
        with patch.object(radar, 'stamp', return_value='fixed'):
            self.assertEqual(radar.daily_filings(daily, '2026-10-05', {123, 456}),
                             radar.index_filings('123|Sample|4/A|2026-10-05|' + source, {123, 456}))

    def test_invalid_daily_json_uses_quarterly_instead_of_caching_an_empty_day(self):
        for bad in ['<html>', '[]', '{}', '[{"dateFiled":"20261004","formType":"4"}]',
                    '[{"dateFiled":"20261005","formType":"4","cik":"123","fileName":"../bad"}]']:
            with self.subTest(bad=bad):
                sec = Mock()
                sec.get.side_effect = [bad, self.archive]
                state = dict(history_from='2026-10-05', indexes=[])
                radar.discover_indexes(sec, self.store, state, {123}, dt.date(2026, 10, 5))
                self.assertEqual(sec.get.call_count, 2)
                self.assertTrue(sec.get.call_args_list[0].args[0].endswith('/index.20261005.json'))
                self.assertTrue(sec.get.call_args_list[1].args[0].endswith('/master.gz'))
                self.assertEqual(len(self.store.records()), 1)

    def test_unverified_quarter_never_marks_dates_or_publishes(self):
        for archive in (self.archive.replace('October 7', 'October 6'),
                        self.archive.split('123|Old')[0], 'Access denied'):
            with self.subTest(archive=archive), patch.object(self.store, 'publish') as publish:
                self.archive = archive
                with self.assertRaises((ValueError, RuntimeError)):
                    radar.run(self.sec, self.store, 5000, self.today)
                publish.assert_not_called()
                self.assertEqual(self.store.state()['indexes'], [])
                self.assertIsNone(self.store.state()['through'])

    def test_empty_week_is_not_complete_and_cannot_replace_public_snapshot(self):
        state = dict(history_from='2026-10-05', sales_history_from='2026-10-05',
                     indexes=['2026-10-05','2026-10-06','2026-10-07'], through='2026-10-07')
        self.store.save_state(state)
        result = radar.snapshot([], state, self.today)
        self.assertFalse(result['coverage']['complete'])
        self.assertFalse(result['sales']['coverage']['complete'])
        with patch.object(self.store, 'publish') as publish, self.assertRaises(RuntimeError):
            radar.run(self.sec, self.store, 5000, self.today)
        publish.assert_not_called()

    def test_failed_batch_saves_retries_without_publishing_a_partial_snapshot(self):
        self.archive = 'Last Data Received: October 7, 2026\n' + self.header + ''.join(
            f'123|Sample|4|2026-10-05|edgar/data/123/0000000123-26-{i:06d}.txt\n' for i in range(50))
        self.sec.get.side_effect = lambda url: 'unavailable' if url.endswith('.txt') else self.read(url)
        with patch.object(self.store, 'publish') as publish, self.assertRaises(RuntimeError):
            radar.run(self.sec, self.store, 5000, self.today)
        publish.assert_not_called()
        self.assertEqual(len([r for r in self.store.records() if r['status'] == 'failed']), 50)


class RadarTests(unittest.TestCase):
    def test_awards_and_option_exercises_are_not_purchases(self):
        for code in ['A', 'M', 'F', 'S', 'G']:
            filing = radar.parse_filing(XML.replace('<transactionCode>P', '<transactionCode>' + code),
                '0000000123-26-000001', '2026-10-05', 'edgar/data/123/0000000123-26-000001.txt')
            self.assertEqual(filing['purchases'], [])

    def test_groups_count_people_not_purchase_rows(self):
        one = record()
        one['payload']['purchases'].append(copy.deepcopy(one['payload']['purchases'][0]))
        self.assertEqual(summary([one])['clusters'], [])
        two = record('789', '0000000123-26-000002')
        result = summary([one, two])['clusters'][0]
        self.assertEqual(result['buyers'], 2)
        self.assertEqual(result['amount'], 600000)

    def test_trading_plans_private_indirect_and_foreign_currency_are_stored_but_not_ranked(self):
        for field, value in [('planned', True), ('private', True), ('direct', False), ('currency', 'CAD')]:
            row = record()
            row['payload']['purchases'][0][field] = value
            self.assertEqual(summary([row])['large'], [])
            self.assertEqual(len(row['payload']['purchases']), 1)

    def test_joint_reporting_is_not_counted_as_a_group(self):
        row = record()
        row['payload']['owners'].append(dict(row['payload']['owners'][0], cik='999'))
        self.assertEqual(summary([row])['clusters'], [])
        self.assertEqual(summary([row])['large'], [])

    def test_retained_footnotes_exclude_reinvestments_and_ipo_programs(self):
        notes = [
            'Shares acquired through the reinvestment of dividends on restricted stock.',
            'Dividends were reinvested pursuant to the stock incentive plan.',
            'Shares purchased pursuant to a directed share program in the initial public offering.',
            'Acquired under an employee stock purchase plan through payroll deductions.',
        ]
        for note in notes:
            row = record()
            row['payload']['notes'] = {'F1': note}
            self.assertEqual(summary([row])['large'], [], note)
            self.assertEqual(len(row['payload']['purchases']), 1)
            self.assertEqual(row['attempts'], 1)
        # An unrelated grant note must not exclude a separately priced buy.
        row = record()
        row['payload']['notes'] = {'F1': 'Restricted stock units granted as compensation.'}
        self.assertEqual(len(summary([row])['large']), 1)

    def test_amendment_suppresses_affected_original_without_double_count(self):
        original, amended = record(), record(accession='0000000123-26-000003')
        amended['payload']['form'] = '4/A'
        amended['payload']['original_date'] = '2026-10-05'
        amended['payload']['purchases'][0]['amount'] = 100000
        self.assertEqual(summary([original, amended])['large'], [])

    def test_index_deduplicates_issuer_owner_accessions_and_rejects_paths(self):
        text = '\n'.join(['123|Company|4|20261005|edgar/data/123/0000000123-26-000001.txt',
            '456|Owner|4|20261005|edgar/data/456/0000000123-26-000001.txt',
            '123|Bad|4|20261005|../secrets', '123|Annual|10-K|20261005|edgar/data/123/0000000123-26-000002.txt'])
        self.assertEqual(len(radar.index_filings(text, {123, 456})), 1)

    def test_repeat_refresh_keeps_history_and_makes_no_filing_or_index_downloads(self):
        class FakeSEC:
            calls = []
            def get(self, url):
                self.calls.append(url)
                if url.endswith('company_tickers.json'):
                    return json.dumps({'0': {'cik_str': 123}})
                raise AssertionError('Stored history requested again: ' + url)
        with tempfile.TemporaryDirectory() as directory:
            store = radar.LocalStore(Path(directory) / 'history.sqlite')
            store.save_state({'history_from': '2026-10-05', 'through': '2026-10-05', 'indexes': ['2026-10-05']})
            store.save([record()])
            sec = FakeSEC()
            with patch.object(store, 'records', wraps=store.records) as reads:
                radar.run(sec, store, 5000, dt.date(2026, 10, 6))
                self.assertEqual(reads.call_count, 1)
            self.assertEqual(len(sec.calls), 1)
            self.assertEqual(store.records()[0]['attempts'], 1)
            self.assertEqual(len(store.records()), 1)
            store.db.close()
    def test_unknown_price_and_stale_transaction_are_not_ranked(self):
        row = record()
        row['payload']['purchases'][0]['date'] = '2026-09-01'
        self.assertEqual(summary([row])['large'], [])
        filing = radar.parse_filing(XML.replace('<value>10</value>', '<value></value>'),
            '0000000123-26-000001', '2026-10-05', 'edgar/data/123/0000000123-26-000001.txt')
        self.assertEqual(filing['purchases'], [])

    def test_non_us_transaction_currency_is_read_from_footnotes(self):
        raw = XML.replace('</ownershipDocument>', '<footnotes><footnote id="F1">Prices in Brazilian reais.</footnote></footnotes></ownershipDocument>')
        filing = radar.parse_filing(raw, '0000000123-26-000001', '2026-10-05', 'edgar/data/123/0000000123-26-000001.txt')
        self.assertEqual(filing['purchases'][0]['currency'], 'BRL')
        self.assertIn('F1', filing['notes'])

    def test_sales_have_their_own_direction_and_count_distinct_sellers(self):
        one, two = sale_record(), sale_record('789', '0000000123-26-000002')
        result = summary([one, two])
        self.assertEqual(result['large'], [])
        self.assertEqual(result['sales']['clusters'][0]['sellers'], 2)
        self.assertEqual(result['sales']['clusters'][0]['amount'], 400000)
        self.assertEqual(result['sales']['large'][0]['holding_reduction']['percent'], 80)

    def test_tax_withholding_exercises_gifts_and_acquisitions_are_not_sales(self):
        for code in ['F', 'M', 'G', 'A', 'P']:
            row = sale_record()
            raw = gzip.decompress(base64.b64decode(row['payload']['ownership_xml_gzip'])).decode()
            raw = raw.replace('<transactionCode>S', '<transactionCode>' + code)
            payload = radar.parse_filing(raw, row['accession'], row['filed_date'], row['source_path'])
            self.assertEqual(payload['sales'], [])

    def test_compact_company_list_covers_the_window_beyond_the_top_five(self):
        # eight companies buy and sell; the top-five lists stop at five, the compact list keeps all of them
        rows = []
        for n in range(8):
            buy = record(accession=f'0000000123-26-0001{n:02d}')
            buy['payload']['issuer_cik'], buy['payload']['symbol'] = 500 + n, f'B{n}'
            buy['payload']['purchases'][0]['amount'] = 150000 + n * 1000
            sale = sale_record(accession=f'0000000123-26-0002{n:02d}')
            sale['payload']['issuer_cik'], sale['payload']['symbol'] = 700 + n, f'S{n}'
            sale['payload']['sales'][0]['amount'] = 250000 + n * 1000
            sale['payload']['sales'][0]['planned'] = n == 7
            rows += [buy, sale]
        small = record(accession='0000000123-26-000399')
        small['payload']['issuer_cik'], small['payload']['symbol'] = 999, 'TINY'
        small['payload']['purchases'][0]['amount'] = radar.MIN_PURCHASE - 1
        result = summary(rows + [small])
        self.assertEqual(len(result['large']), 5)
        bought, sold = result['companies'], result['sales']['companies']
        self.assertEqual([c['symbol'] for c in bought], [f'B{n}' for n in range(7, -1, -1)])
        self.assertEqual(set(bought[0]), {'symbol', 'name', 'amount', 'buyers', 'start', 'end'})
        self.assertEqual(len(sold), 8)
        self.assertEqual(sold[0]['symbol'], 'S7')
        self.assertEqual(sold[0]['planned_amount'], sold[0]['amount'])
        self.assertNotIn('planned_amount', sold[1])
        self.assertEqual(sold[0]['sellers'], 1)
        with patch.object(radar, 'MAP_COMPANIES', 3):
            self.assertEqual(len(summary(rows)['companies']), 3)

    def test_planned_sales_are_included_and_marked(self):
        row = sale_record()
        row['payload']['sales'][0]['planned'] = True
        card = summary([row])['sales']['large'][0]
        self.assertEqual(card['planned_amount'], card['amount'])

    def test_absent_zero_and_ambiguous_holdings_are_handled(self):
        self.assertIsNone(summary([sale_record(after=None)])['sales']['large'][0]['holding_reduction'])
        self.assertEqual(summary([sale_record(after=0)])['sales']['large'][0]['holding_reduction']['percent'], 100)
        row = sale_record()
        raw = gzip.decompress(base64.b64decode(row['payload']['ownership_xml_gzip'])).decode()
        transaction = raw[raw.index('<nonDerivativeTransaction>'):raw.index('</nonDerivativeTransaction>') + len('</nonDerivativeTransaction>')]
        for code in ['M', 'F', 'P']:
            mixed = raw.replace('</nonDerivativeTable>', transaction.replace('<transactionCode>S', '<transactionCode>' + code) + '</nonDerivativeTable>')
            payload = radar.parse_filing(mixed, row['accession'], row['filed_date'], row['source_path'])
            self.assertNotIn('holding_reduction_pct', payload['sales'][0])

    def test_multiple_sale_rows_use_consistent_balances_only(self):
        row = sale_record()
        raw = gzip.decompress(base64.b64decode(row['payload']['ownership_xml_gzip'])).decode()
        transaction = raw[raw.index('<nonDerivativeTransaction>'):raw.index('</nonDerivativeTransaction>') + len('</nonDerivativeTransaction>')]
        repeated = raw.replace('</nonDerivativeTable>', transaction + '</nonDerivativeTable>')
        payload = radar.parse_filing(repeated, row['accession'], row['filed_date'], row['source_path'])
        self.assertAlmostEqual(payload['sales'][0]['holding_reduction_pct'], 88.9)
        inconsistent = raw.replace('</nonDerivativeTable>', transaction.replace('<value>5000</value>', '<value>4000</value>') + '</nonDerivativeTable>')
        payload = radar.parse_filing(inconsistent, row['accession'], row['filed_date'], row['source_path'])
        self.assertNotIn('holding_reduction_pct', payload['sales'][0])

    def test_sales_filters_and_amendments(self):
        for field, value in [('private', True), ('direct', False), ('currency', 'CAD'), ('date', '2026-09-01')]:
            row = sale_record()
            row['payload']['sales'][0][field] = value
            self.assertEqual(summary([row])['sales']['large'], [])
        original, amended = sale_record(), sale_record(accession='0000000123-26-000003')
        amended['payload']['form'] = '4/A'
        amended['payload']['original_date'] = original['filed_date']
        self.assertEqual(summary([original, amended])['sales']['large'], [])

    def test_original_ownership_xml_is_retained_for_local_reprocessing(self):
        payload = record()['payload']
        self.assertEqual(gzip.decompress(base64.b64decode(payload['ownership_xml_gzip'])).decode(), XML)

    def test_legacy_purchase_only_cache_is_never_redownloaded_for_sales(self):
        class FakeSEC:
            def __init__(self):
                self.calls = []
            def get(self, url):
                self.calls.append(url)
                if url.endswith('company_tickers.json'):
                    return json.dumps({'0': {'cik_str': 123}})
                raise AssertionError('Stored history requested again: ' + url)
        with tempfile.TemporaryDirectory() as directory:
            store = radar.LocalStore(Path(directory) / 'history.sqlite')
            state = {'history_from': '2026-10-05', 'through': '2026-10-05', 'indexes': ['2026-10-05']}
            store.save_state(state)
            legacy = record()
            for key in ['schema_version', 'sales', 'ownership_xml_gzip']:
                legacy['payload'].pop(key)
            store.save([legacy])
            sec = FakeSEC()
            result = radar.run(sec, store, 5000, dt.date(2026, 10, 6))
            self.assertEqual(len(sec.calls), 1)
            self.assertEqual(store.records()[0], legacy)
            self.assertEqual(result['sales']['history_from'], '2026-10-06')
            self.assertFalse(result['sales']['coverage']['complete'])
            self.assertEqual(len(result['large']), 1)
            store.db.close()
    def test_new_sale_is_downloaded_once_and_appended_to_legacy_history(self):
        class FakeSEC:
            def __init__(self):
                self.calls = []
            def get(self, url):
                self.calls.append(url)
                if url.endswith('company_tickers.json'):
                    return json.dumps({'0': {'cik_str': 123}})
                if url.endswith('index.20261006.json'):
                    return json.dumps([dict(cik='123', formType='4', dateFiled='20261006',
                        fileName='edgar/data/123/0000000123-26-000002.txt')])
                if url.endswith('0000000123-26-000002.txt'):
                    return gzip.decompress(base64.b64decode(sale_record()['payload']['ownership_xml_gzip'])).decode()
                raise AssertionError('Unexpected download: ' + url)
        with tempfile.TemporaryDirectory() as directory:
            store = radar.LocalStore(Path(directory) / 'history.sqlite')
            store.save_state({'history_from': '2026-10-05', 'through': '2026-10-05', 'indexes': ['2026-10-05']})
            legacy = record()
            for key in ['schema_version', 'sales', 'ownership_xml_gzip']:
                legacy['payload'].pop(key)
            store.save([legacy])
            sec = FakeSEC()
            first = radar.run(sec, store, 5000, dt.date(2026, 10, 7))
            second = radar.run(sec, store, 5000, dt.date(2026, 10, 7))
            self.assertEqual(first['sales']['large'][0]['amount'], 200000)
            self.assertTrue(second['sales']['coverage']['complete'])
            self.assertEqual(len(store.records()), 2)
            self.assertEqual(store.records()[0], legacy)
            self.assertEqual(store.records()[1]['attempts'], 1)
            self.assertEqual(sum(u.endswith('.txt') for u in sec.calls), 1)
            self.assertEqual(sum('/daily-index/' in u for u in sec.calls), 1)
            self.assertFalse(any('/full-index/' in u for u in sec.calls))
            store.db.close()


if __name__ == '__main__':
    unittest.main()
