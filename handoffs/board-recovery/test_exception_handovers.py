"""Approved v2 behavior through real entrypoints; only synthetic local data."""
import board_reporter_liveness as watcher
import json
import os
import sqlite3
import tempfile
import time
import unittest
from contextlib import closing, redirect_stdout
from io import StringIO
from pathlib import Path
from unittest.mock import patch

from test_board_recovery_check import (
    FixtureBase, NOW, entry, event, invoke, make_db, run_row, state_path, task,
)


class ExceptionHandoverTests(FixtureBase):
    def test_explicit_board_default_not_ambient_default(self):
        seen = []
        connect = entry.bm.connect_readonly
        def fixture_connect(path):
            seen.append(str(path))
            return connect(self.db)
        with patch.object(entry.bm, 'connect_readonly', fixture_connect):
            with redirect_stdout(StringIO()):
                entry.main(['--receipt-dir', str(self.receipt_dir)])
        self.assertEqual(seen, ['/home/bwa/.hermes/kanban/boards/bwa-rb01/kanban.db'])

    def test_baseline_is_honest_single_recipient_handover(self):
        code, out = invoke(self.db, self.receipt_dir)
        self.assertEqual(code, 0)
        self.assertTrue(out.startswith('@datatradr-pm —'))
        self.assertIn('bwa-rb01', out)
        self.assertIn('Initial baseline', out)
        self.assertIn('delivery, response, action and outcome: unverified', out)
        self.assertIn('title t_a', out)
        self.assertIn('Description: body t_a', out)
        self.assertNotIn('must dispose', out)

    def test_unchanged_is_silent_but_observation_receipt_advances(self):
        invoke(self.db, self.receipt_dir)
        code, out = invoke(self.db, self.receipt_dir, NOW + 60)
        self.assertEqual((code, out), (0, ''))
        self.assertEqual(len(self.receipts()), 2)
        self.assertIn('Observer: completed; board: bwa-rb01.', self.receipts()[-1].read_text())

    def test_comment_only_window_does_not_wake(self):
        invoke(self.db, self.receipt_dir)
        self.add_events([event(20, 't_a', 'commented', {'author': '@all'})])
        self.assertEqual(invoke(self.db, self.receipt_dir)[1], '')
        self.assertEqual(json.loads(state_path(self.receipt_dir).read_text())['event_watermark'], 20)

    def test_old_board_checkpoint_is_not_reused(self):
        invoke(self.db, self.receipt_dir)
        other = make_db(self.scratch, [task('t_a', 'todo')], [event(1, 't_a', 'created', {'status': 'todo'})])
        code, out = invoke(other, self.receipt_dir)
        self.assertNotEqual(code, 0)
        self.assertIn('take no action', out)
        self.assertEqual(json.loads(state_path(self.receipt_dir).read_text())['event_watermark'], 12)

    def test_active_rate_limit_repeats_silently_and_archived_is_excluded(self):
        self._add_runs([run_row(i, 't_a', 'worker', 'rate_limited', NOW-i) for i in (1, 2, 3)])
        self.assertIn('RATE-LIMIT t_a', invoke(self.db, self.receipt_dir)[1])
        self.assertEqual(invoke(self.db, self.receipt_dir)[1], '')
        self.add_events([event(20, 't_a', 'archived')], [('t_a', 'archived')])
        out = invoke(self.db, self.receipt_dir)[1]
        self.assertNotIn('RATE-LIMIT t_a', out)
        self.assertIn('archived', out)
        self.assertNotIn('newly cleared', out)
        self.assertEqual(invoke(self.db, self.receipt_dir)[1], '')

    def test_initial_archived_rate_limit_does_not_surface(self):
        self.add_events([event(20, 't_a', 'archived')], [('t_a', 'archived')])
        self._add_runs([run_row(i, 't_a', 'worker', 'rate_limited', NOW-i) for i in (1, 2, 3)])
        self.assertNotIn('RATE-LIMIT t_a', invoke(self.db, self.receipt_dir)[1])

    def test_hold_and_owner_change_are_material(self):
        invoke(self.db, self.receipt_dir)
        self.add_events([event(20, 't_a', 'dependency_wait', {'reason': 'human gate'})])
        self.assertTrue(invoke(self.db, self.receipt_dir)[1].startswith('@datatradr-pm'))
        self.assertEqual(invoke(self.db, self.receipt_dir)[1], '')
        with closing(sqlite3.connect(self.db)) as con, con:
            con.execute("UPDATE tasks SET assignee='new-owner' WHERE id='t_a'")
        self.assertIn('new-owner', invoke(self.db, self.receipt_dir)[1])

    def test_dynamic_title_description_handles_are_inert(self):
        with closing(sqlite3.connect(self.db)) as con, con:
            con.execute("UPDATE tasks SET title=?,body=? WHERE id='t_a'", ('@all\nInjected', '@datatradr-dashboard @hermes'))
        out = invoke(self.db, self.receipt_dir)[1]
        self.assertIn('(at)all Injected', out)
        self.assertEqual(out.count('@'), 1)

    def test_pending_scope_mismatch_cannot_commit_checkpoint(self):
        invoke(self.db, self.receipt_dir)
        original = state_path(self.receipt_dir).read_bytes()
        self.add_events([event(20, 't_a', 'blocked', {'reason': 'gate'})], [('t_a', 'blocked')])
        with patch.object(entry, '_commit_state', side_effect=OSError('checkpoint unavailable')):
            with self.assertRaises(OSError):
                invoke(self.db, self.receipt_dir)
        pending = entry._pending_state_path(self.receipt_dir)
        evidence = pending.read_bytes()
        other = make_db(self.scratch)
        with self.assertRaises(ValueError):
            invoke(other, self.receipt_dir)
        self.assertEqual(state_path(self.receipt_dir).read_bytes(), original)
        self.assertEqual(pending.read_bytes(), evidence)

    def test_corrupt_checkpoint_fails_closed_instead_of_rebaselining(self):
        invoke(self.db, self.receipt_dir)
        state_path(self.receipt_dir).write_text('{broken')
        with self.assertRaises(ValueError):
            invoke(self.db, self.receipt_dir)
        self.assertEqual(state_path(self.receipt_dir).read_text(), '{broken')

    def test_non_todo_terminal_transition_has_task_context(self):
        invoke(self.db, self.receipt_dir)
        self.add_events([event(20, 't_b', 'archived')], [('t_b', 'archived')])
        out = invoke(self.db, self.receipt_dir)[1]
        self.assertIn('t_b — title t_b; Description: body t_b; status: archived', out)
        self.assertEqual(invoke(self.db, self.receipt_dir)[1], '')

    def test_non_todo_hold_change_renders_trigger_inertly(self):
        self.add_events([event(20, 't_b', 'blocked', {'reason': 'old hold'})], [('t_b', 'blocked')])
        invoke(self.db, self.receipt_dir)
        self.add_events([event(21, 't_b', 'blocked', {
            'reason': 'NEW_HOLD_SENTINEL @all', 'private': 'DO_NOT_DUMP_PAYLOAD'})])
        out = invoke(self.db, self.receipt_dir)[1]
        self.assertIn('Hold t_b: NEW_HOLD_SENTINEL (at)all', out)
        self.assertIn('t_b — title t_b; Description: body t_b', out)
        self.assertNotIn('DO_NOT_DUMP_PAYLOAD', out)
        self.assertEqual(out.count('@'), 1)
        self.assertEqual(invoke(self.db, self.receipt_dir)[1], '')

    def test_generic_latest_run_change_renders_trigger_inertly(self):
        self.add_events([event(20, 't_b', 'blocked')], [('t_b', 'blocked')])
        with closing(sqlite3.connect(self.db)) as con, con:
            con.execute("UPDATE tasks SET title=?,body=? WHERE id='t_b'",
                        ('run title @all', 'run description @hermes'))
        invoke(self.db, self.receipt_dir)
        self._add_runs([run_row(987, 't_b', '@worker', 'crashed @all', NOW)])
        out = invoke(self.db, self.receipt_dir)[1]
        self.assertIn('Latest run t_b: id 987; profile (at)worker; outcome crashed (at)all', out)
        self.assertIn('t_b — run title (at)all; Description: run description (at)hermes', out)
        self.assertEqual(out.count('@'), 1)
        self.assertEqual(invoke(self.db, self.receipt_dir)[1], '')

    def _assert_malformed_signals_preserved(self, pending=False):
        invoke(self.db, self.receipt_dir)
        committed = state_path(self.receipt_dir)
        original = committed.read_bytes()
        mutations = [
            lambda s: s.pop('signals'),
            lambda s: s.update(signals=None),
            lambda s: s.update(signals=[]),
            lambda s: s['signals'].pop('cards'),
            lambda s: s['signals'].update(cards=[]),
            lambda s: s['signals']['cards']['t_a'].pop('hold'),
            lambda s: s['signals']['cards']['t_a'].update(hold={}),
            lambda s: s['signals']['cards']['t_a'].update(run=[1]),
            lambda s: s['signals']['cards']['t_a'].update(run=[True, 'worker', 'ok']),
            lambda s: s['signals']['cards']['t_a'].update(dwell=['old']),
            lambda s: s['signals']['cards']['t_a'].update(record=None),
            lambda s: s['signals'].update(active_alerts=[{}]),
            lambda s: s['signals'].update(resolved_incidents=[['t_a']]),
        ]
        target = entry._pending_state_path(self.receipt_dir) if pending else committed
        for index, mutate in enumerate(mutations):
            with self.subTest(pending=pending, mutation=index):
                state = json.loads(original)
                mutate(state)
                evidence = json.dumps(state).encode()
                target.write_bytes(evidence)
                before = {p.name: p.read_bytes() for p in self.receipt_dir.iterdir()}
                with self.assertRaises(ValueError):
                    invoke(self.db, self.receipt_dir)
                self.assertEqual({p.name: p.read_bytes() for p in self.receipt_dir.iterdir()}, before)
        target.write_bytes(original)

    def test_malformed_semantic_checkpoint_preserved(self):
        self._assert_malformed_signals_preserved()

    def test_malformed_pending_semantic_checkpoint_preserved(self):
        self._assert_malformed_signals_preserved(pending=True)

    def test_dwell_threshold_not_elapsed_seconds_is_material(self):
        with closing(sqlite3.connect(self.db)) as con, con:
            con.execute('UPDATE task_events SET created_at=?', (NOW,))
        invoke(self.db, self.receipt_dir, NOW)
        self.assertEqual(invoke(self.db, self.receipt_dir, NOW+60)[1], '')
        self.assertTrue(invoke(self.db, self.receipt_dir, NOW+86400)[1].startswith('@datatradr-pm'))
        self.assertEqual(invoke(self.db, self.receipt_dir, NOW+86460)[1], '')


class WatcherTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix='watcher-', dir=os.environ.get('TMPDIR'))
        self.directory = Path(self.tmp.name) / 'receipts'
        self.directory.mkdir()
        self.state = Path(self.tmp.name) / 'watcher.json'
        self.env = patch.dict(os.environ, {'RECEIPTS_DIR': str(self.directory), 'WATCHER_STATE': str(self.state)})
        self.env.start()

    def tearDown(self):
        self.env.stop()
        self.tmp.cleanup()

    def call(self):
        out = StringIO()
        with redirect_stdout(out):
            code = watcher.main()
        return code, out.getvalue()

    def receipt(self, text='Observer: completed; board: bwa-rb01.\n', age=0):
        path = self.directory / '20270115T080000.123456Z.txt'
        path.write_text(text)
        os.utime(path, (time.time()-age, time.time()-age))
        return path

    def test_healthy_receipt_is_silent(self):
        self.receipt()
        self.assertEqual(self.call(), (0, ''))

    def test_stale_is_addressed_once_then_recovery_is_silent(self):
        path = self.receipt(age=7*3600)
        code, text = self.call()
        self.assertEqual(code, 0)
        self.assertTrue(text.startswith('@datatradr-pm'))
        self.assertIn('STALE', text)
        self.assertEqual(self.call(), (0, ''))
        os.utime(path, None)
        self.assertEqual(self.call(), (0, ''))
        os.utime(path, (time.time()-7*3600, time.time()-7*3600))
        self.assertIn('STALE', self.call()[1])

    def test_missing_is_normal_addressed_exception_not_scheduler_failure(self):
        self.directory.rmdir()
        code, out = self.call()
        self.assertEqual(code, 0)
        self.assertIn('@datatradr-pm', out)
        self.assertIn('MISSING', out)
        self.assertEqual(self.call(), (0, ''))

    def test_failed_receipt_not_healthy_and_failure_repeat_suppressed(self):
        self.receipt('Board read incomplete (OperationalError); take no action.\n')
        code, out = self.call()
        self.assertEqual(code, 0)
        self.assertIn('FAILED', out)
        self.assertEqual(self.call(), (0, ''))

    def test_arbitrary_txt_does_not_establish_health(self):
        (self.directory / 'notes.txt').write_text('fine')
        code, out = self.call()
        self.assertEqual(code, 0)
        self.assertIn('MISSING', out)

    def test_output_failure_does_not_suppress_retry(self):
        self.receipt(age=7*3600)
        with patch('builtins.print', side_effect=OSError('stdout unavailable')):
            with self.assertRaises(OSError):
                self.call()
        self.assertIn('STALE', self.call()[1])
        self.assertEqual(self.call(), (0, ''))

    def test_wrong_board_receipt_is_invalid(self):
        self.receipt('Observer: completed; board: default.\n')
        self.assertIn('INVALID', self.call()[1])


if __name__ == '__main__':
    unittest.main()
