"""Rovo-specific policy checks: exact destinations, no wildcard or fallback."""
import copy
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'network'))
import agent_profile  # noqa: E402
import policy  # noqa: E402


class RovoPolicyTests(unittest.TestCase):
    def setUp(self):
        self.value = json.loads((ROOT / 'agent/policies/default.json').read_text())
        self.rules = agent_profile.load(ROOT / agent_profile.PROFILE).policy_rules()

    def validate(self, value):
        policy.validate(value, self.rules)

    def test_shipped_policy_is_exact_and_accepted(self):
        self.validate(copy.deepcopy(self.value))
        profile = self.value['profiles']['rovodev-account']
        self.assertEqual(profile['destinations'], [
            {'host': 'as.atlassian.com', 'port': 443},
            {'host': 'api.atlassian.com', 'port': 443},
            {'host': 'api.statsig.com', 'port': 443},
            {'host': 'mcp.atlassian.com', 'port': 443},
            {'host': 'acli.atlassian.com', 'port': 443},
        ])
        self.assertEqual(
            {(d['host'], d['port']) for d in profile['destinations']},
            {('as.atlassian.com', 443), ('api.atlassian.com', 443), ('api.statsig.com', 443),
             ('mcp.atlassian.com', 443), ('acli.atlassian.com', 443)})
        self.assertEqual(profile['authentication'], 'account')
        self.assertTrue(profile['disable_optional_traffic'])
        self.assertEqual(set(self.rules['methods']), {'account'})

    def test_undeclared_destination_requires_a_separate_profile(self):
        value = copy.deepcopy(self.value)
        value['profiles']['rovodev-account']['destinations'].append({'host': 'example.test', 'port': 443})
        with self.assertRaisesRegex(policy.PolicyError, 'exact base profile'):
            self.validate(value)

    def test_undeclared_host_replacing_a_required_host_is_rejected(self):
        value = copy.deepcopy(self.value)
        value['profiles']['rovodev-account']['destinations'][1] = {'host': 'example.test', 'port': 443}
        with self.assertRaises(policy.PolicyError):
            self.validate(value)

    def test_different_port_is_rejected(self):
        # Index 1 is api.atlassian.com; index 4 is the plugin download host acli.atlassian.com.
        for index in (1, 4):
            for port in (80, 8443):
                with self.subTest(index=index, port=port):
                    value = copy.deepcopy(self.value)
                    value['profiles']['rovodev-account']['destinations'][index]['port'] = port
                    with self.assertRaisesRegex(policy.PolicyError, 'non-HTTPS port'):
                        self.validate(value)

    def test_old_three_host_policy_is_rejected(self):
        value = copy.deepcopy(self.value)
        value['profiles']['rovodev-account']['destinations'] = [
            {'host': 'as.atlassian.com', 'port': 443},
            {'host': 'api.atlassian.com', 'port': 443},
            {'host': 'api.statsig.com', 'port': 443},
        ]
        with self.assertRaisesRegex(policy.PolicyError, 'required authentication hosts'):
            self.validate(value)

    def test_old_four_host_policy_is_rejected(self):
        # rovodev-2026-12-09-v3 lacked the plugin download host acli.atlassian.com.
        value = copy.deepcopy(self.value)
        value['revision'] = 'rovodev-2026-12-09-v3'
        value['profiles']['rovodev-account']['destinations'] = [
            {'host': 'as.atlassian.com', 'port': 443},
            {'host': 'api.atlassian.com', 'port': 443},
            {'host': 'api.statsig.com', 'port': 443},
            {'host': 'mcp.atlassian.com', 'port': 443},
        ]
        with self.assertRaisesRegex(policy.PolicyError, 'required authentication hosts'):
            self.validate(value)

    def test_wildcard_or_ip_destination_is_rejected(self):
        for host in ('*.atlassian.com', '10.0.0.1'):
            with self.subTest(host=host):
                value = copy.deepcopy(self.value)
                value['profiles']['rovodev-account']['destinations'] = [{'host': host, 'port': 443}]
                with self.assertRaises(policy.PolicyError):
                    self.validate(value)

    def test_no_unrestricted_fallback_profile(self):
        value = copy.deepcopy(self.value)
        value['profiles']['unrestricted'] = {
            'authentication': 'custom', 'disable_optional_traffic': False,
            'destinations': [{'host': 'example.test', 'port': 443}]}
        with self.assertRaises(policy.PolicyError):
            self.validate(value)
        self.assertNotIn('network-unrestricted', json.dumps(self.value))


if __name__ == '__main__':
    unittest.main()
