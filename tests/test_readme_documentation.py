import tempfile
from pathlib import Path
import unittest

from tools.check_readme_documentation import documentation_issues, validate_systems, validate_individuals


class ReadmeDocumentationTests(unittest.TestCase):
    active = {('CAPCOM', 'CPS1'): 'CAPCOM CPS1'}
    reserve = {'CAVE CV1000'}
    text = ('## Available Arcade Systems\n\n| Manufacturer or family | Systems |\n'
            '|---|---|\n| CAPCOM | CPS1 |\n\n### Reserve Systems\n\n- CAVE CV1000\n')

    def check(self, text):
        return validate_systems(text, self.active, self.reserve)

    def test_correct_inventory(self):
        self.assertEqual([], self.check(self.text))

    def test_missing_system_and_reserve(self):
        issues = self.check(self.text.replace('| CAPCOM | CPS1 |\n', '').replace('- CAVE CV1000\n', ''))
        self.assertTrue(any('Missing system' in issue for issue in issues))
        self.assertTrue(any('Missing Reserve' in issue for issue in issues))

    def test_wrong_group_and_unavailable_system(self):
        issues = self.check(self.text.replace('| CAPCOM | CPS1 |', '| SEGA | CPS1, FUTURE |'))
        self.assertEqual(2, sum('incorrectly grouped' in issue for issue in issues))

    def test_duplicates(self):
        issues = self.check(self.text.replace('CPS1 |', 'CPS1, CPS1 |') + '- CAVE CV1000\n')
        self.assertEqual(2, sum('Duplicate' in issue for issue in issues))

    def test_managed_system_cannot_be_reserve(self):
        self.assertTrue(any('misclassified' in issue for issue in self.check(self.text + '- CAPCOM CPS1\n')))

    def test_missing_local_link_and_public_source_wording(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / 'README.md').write_text('[missing](docs/missing.md)\nGitee\n', encoding='utf-8')
            self.assertEqual(2, len(documentation_issues(root)))

    def test_unicode_and_external_links_are_allowed(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / 'README.md').write_text('├── → [source](https://example.org)\n', encoding='utf-8')
            self.assertEqual([], documentation_issues(root))

    def test_missing_heading_link(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / 'README.md').write_text('# Title\n[bad](#missing)\n[good](#title)\n', encoding='utf-8')
            self.assertEqual(1, len(documentation_issues(root)))


class IndividualSubscriptionTests(unittest.TestCase):
    inventory = [{'group': 'CAPCOM', 'db_id': 'owner/project/cps1', 'url': 'https://example.org/cps1.json.zip'}]
    text = ('\n## Individual Arcade Systems\n\n### CAPCOM\n\n```ini\n'
            '[owner/project/cps1]\ndb_url = https://example.org/cps1.json.zip\n```\n\n## How it works\n')

    def check(self, text):
        return validate_individuals(text, self.inventory)

    def test_complete_correct_configuration(self):
        self.assertEqual([], self.check(self.text))

    def test_missing_subscription(self):
        self.assertTrue(any('Missing individual subscription' in issue for issue in self.check(self.text.replace('```ini', '```text'))))

    def test_wrong_artifact_url(self):
        self.assertTrue(any('artifact URL' in issue for issue in self.check(self.text.replace('cps1.json.zip', 'wrong.json.zip'))))

    def test_wrong_group(self):
        self.assertTrue(any('Incorrect subscription group' in issue for issue in self.check(self.text.replace('### CAPCOM', '### SEGA'))))

    def test_excluded_subscription_and_missing_identity(self):
        issues = self.check(self.text.replace('owner/project/cps1', 'owner/project/complete'))
        self.assertTrue(any('excluded' in issue for issue in issues))
        self.assertTrue(any('Missing individual subscription' in issue for issue in issues))

    def test_duplicate_in_separate_blocks(self):
        block = self.text.split('## How it works')[0]
        extra = '### CAPCOM\n\n```ini\n[owner/project/cps1]\ndb_url = https://example.org/cps1.json.zip\n```\n'
        self.assertTrue(any('Duplicate' in issue for issue in self.check(block + extra)))

    def test_duplicate_within_block(self):
        text = self.text.replace('\n```\n', '\n[owner/project/cps1]\ndb_url = https://example.org/cps1.json.zip\n```\n')
        self.assertTrue(any('Invalid individual configuration' in issue for issue in self.check(text)))


class CurrentDocumentationFactsTests(unittest.TestCase):
    def setUp(self):
        self.facts={
            'test-system':{'authority':'upstream/project','status':'Managed','rbfs':2},
            'arcade-systems-complete':{'authority':'DownloaderPLUS','status':'Aggregate','rbfs':3,
                                      'primaries':7,'alternatives':9,'files':21}}
        self.text=('| Module | Authority | Status | RBF records |\n|---|---|---|---:|\n'
                   '| `test-system` | `upstream/project` | Managed | 2 |\n'
                   '| `arcade-systems-complete` | `DownloaderPLUS` | Aggregate | 3 |\n\n'
                   '| Complete record | Count |\n|---|---:|\n'
                   '| Primary MRAs | 7 |\n| Alternative MRAs | 9 |\n'
                   '| RBF records | 3 |\n| Unique file destinations | 21 |\n')

    def check(self,text):
        from tools.check_readme_documentation import validate_current_tables
        return validate_current_tables(text,self.facts)

    def test_current_facts_match_without_rewriting(self):
        before=self.text
        self.assertEqual(self.check(self.text),[])
        self.assertEqual(self.text,before)

    def test_wrong_authority_state_and_core_records_are_reported(self):
        for old,new,field in [('upstream/project','other/project','authority'),('Managed','Reserve','status'),
                              ('Managed | 2','Managed | 0','rbfs')]:
            with self.subTest(field=field):self.assertTrue(any(field in issue for issue in self.check(self.text.replace(old,new))))

    def test_missing_stale_duplicate_and_renamed_modules_are_reported(self):
        line='| `test-system` | `upstream/project` | Managed | 2 |\n'
        for text in [self.text.replace(line,''),self.text.replace('test-system','old-system'),self.text.replace(line,line+line)]:
            self.assertTrue(self.check(text))

    def test_complete_counts_are_independently_checked(self):
        for label in ['Primary MRAs','Alternative MRAs','RBF records','Unique file destinations']:
            import re
            text=re.sub(r'(\| '+label+r' \| )[^|]+( \|)',r'\g<1>999\2',self.text)
            self.assertIn('Incorrect current Complete inventory',self.check(text))

    def test_runtime_inventory_reference_remains_current_as_file_counts_change(self):
        from tools.check_readme_documentation import validate_current_tables
        facts=self.facts
        text=self.text.replace('| Unique file destinations | 21 |',
            '| Unique file destinations | [Complete manifest](../dist/arcade-systems-complete/manifest.json) |')
        for count in [2277,2300]:
            facts['arcade-systems-complete']['files']=count
            self.assertEqual(validate_current_tables(text,facts),[])
        self.assertTrue(validate_current_tables(text.replace(
            '../dist/arcade-systems-complete/manifest.json','../dist/naomi-mvc2/manifest.json'),facts))

    def test_missing_table_fails_without_a_rewrite(self):
        from tools.common.database import ValidationError
        with self.assertRaises(ValidationError):self.check('No current facts table')

    def test_subscription_examples_require_published_id_and_exact_url(self):
        from tools.check_readme_documentation import subscription_issues
        identity='hyp36rmax/MisterFPGA-DownloaderPLUS/test-system'
        expected={identity:'https://example.org/test-system.json.zip'}
        text='```ini\n['+identity+']\ndb_url = '+expected[identity]+'\n```'
        self.assertEqual(subscription_issues(text,expected),[])
        for wrong in [text.replace('test-system.json.zip','wrong.json.zip'),
                      text.replace('db_url = '+expected[identity],''),text.replace('/test-system]','/old-system]')]:
            self.assertTrue(subscription_issues(wrong,expected))

    def test_installer_table_rejects_wrong_owner_file_and_automatic_execution(self):
        from tools.check_readme_documentation import validate_installation_table
        expected=[('official','Scripts/setup.sh','Manual')]
        text='| Installer owner | Installed file | Activation |\n|---|---|---|\n| `official` | `Scripts/setup.sh` | Manual |\n'
        self.assertEqual(validate_installation_table(text,expected),[])
        for old,new in [('official','derived'),('setup.sh','retired.sh'),('Manual','Automatic')]:
            self.assertTrue(validate_installation_table(text.replace(old,new),expected))

    def test_installer_package_version_slots_preserve_ownership_and_activation(self):
        from tools.check_readme_documentation import validate_installation_table
        for game in ['mvc2','cvs2']:
            owner='naomi-'+game
            text=('| Installer owner | Installed file | Activation |\n|---|---|---|\n'
                  f'| `{owner}` | `Scripts/{game}-mister-<version>.tar.gz` | Package |\n')
            for version in ['0.9','0.9.3','12.34.56']:
                expected=[(owner,f'Scripts/{game}-mister-{version}.tar.gz','Package')]
                self.assertEqual(validate_installation_table(text,expected),[])
                for wrong in [text.replace(owner,'official'),text.replace('Package','Automatic'),
                              text.replace('<version>',version),text+text.splitlines()[-1]+'\n',
                              text.replace('.tar.gz','.zip'),text.replace(game+'-mister','other-mister')]:
                    self.assertTrue(validate_installation_table(wrong,expected))
            for version in ['nightly','0.9-rc1']:
                self.assertTrue(validate_installation_table(text,[
                    (owner,f'Scripts/{game}-mister-{version}.tar.gz','Package')]))

    def test_published_current_guidance_matches_actual_records(self):
        from tools.check_readme_documentation import current_documentation_issues
        self.assertEqual(current_documentation_issues(),[])
