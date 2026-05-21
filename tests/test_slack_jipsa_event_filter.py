from __future__ import annotations

import importlib.util
from pathlib import Path
import unittest


MODULE_PATH = (
    Path(__file__).resolve().parents[1]
    / 'templates'
    / 'scripts'
    / 'slack-jipsa'
    / 'event_filter.py'
)

spec = importlib.util.spec_from_file_location('slack_jipsa_event_filter', MODULE_PATH)
event_filter = importlib.util.module_from_spec(spec)
assert spec.loader is not None
spec.loader.exec_module(event_filter)


class SlackJipsaEventFilterTest(unittest.TestCase):
    def test_allows_normal_messages_and_bot_messages(self) -> None:
        self.assertTrue(event_filter.should_process_message_event({'type': 'message'}))
        self.assertTrue(event_filter.should_process_message_event({
            'type': 'message',
            'subtype': 'bot_message',
        }))

    def test_ignores_irrelevant_message_subtypes(self) -> None:
        for subtype in ('message_changed', 'message_deleted', 'channel_join', 'channel_leave'):
            with self.subTest(subtype=subtype):
                self.assertFalse(event_filter.should_process_message_event({
                    'type': 'message',
                    'subtype': subtype,
                }))

    def test_ignores_non_message_events(self) -> None:
        self.assertFalse(event_filter.should_process_message_event({'type': 'reaction_added'}))

    def test_classifies_other_bot_without_treating_humans_as_bots(self) -> None:
        target_user = 'U_MIRI'
        self_bot = 'U_SELF_BOT'

        self.assertTrue(event_filter.is_other_bot_message({
            'type': 'message',
            'subtype': 'bot_message',
            'bot_id': 'B_OTHER',
        }, target_user, self_bot))
        self.assertFalse(event_filter.is_other_bot_message({
            'type': 'message',
            'user': 'U_OTHER_HUMAN',
        }, target_user, self_bot))
        self.assertTrue(event_filter.is_other_human_message({
            'type': 'message',
            'user': 'U_OTHER_HUMAN',
        }, target_user, self_bot))

    def test_self_and_target_user_are_not_other_bot(self) -> None:
        target_user = 'U_MIRI'
        self_bot = 'U_SELF_BOT'

        self.assertFalse(event_filter.is_other_bot_message({
            'type': 'message',
            'user': target_user,
        }, target_user, self_bot))
        self.assertFalse(event_filter.is_other_bot_message({
            'type': 'message',
            'subtype': 'bot_message',
            'user': self_bot,
        }, target_user, self_bot))


if __name__ == '__main__':
    unittest.main()
