from docs_checks.reference import commands, config_paths, env_vars, twig_helpers, undocumented, undocumented_twig, run, release_mismatches


def test_commands_are_read_from_console_classes(docs_tree):
    root = docs_tree({
        "pkg/src/Console/Command/A.php": "<?php $this->setName('mage-obsidian:frontend:config');",
        "pkg/src/Console/Command/B.php": "<?php #[AsCommand(name: 'mage-obsidian:cms:jit')] class B {}",
        "pkg/src/Console/Command/C.php": "<?php protected static $defaultName = 'mage-obsidian:i18n:collect';",
    })
    assert commands([root / "pkg"]) == ["mage-obsidian:cms:jit", "mage-obsidian:frontend:config", "mage-obsidian:i18n:collect"]


def test_config_paths_join_section_group_field(docs_tree):
    root = docs_tree({"pkg/src/etc/adminhtml/system.xml": """<config><system>
<section id="mage_obsidian"><group id="navigation"><field id="retain"/><field id="progress"/></group></section>
</system></config>"""})
    assert config_paths([root / "pkg"]) == ["mage_obsidian/navigation/progress", "mage_obsidian/navigation/retain"]


def test_config_paths_prefer_explicit_config_path(docs_tree):
    root = docs_tree({"pkg/src/etc/adminhtml/system.xml": """<config><system>
<section id="mage_obsidian_frontend">
<group id="speculation"><field id="retain"><config_path>mage_obsidian/navigation/retain</config_path></field><field id="plain"/></group>
<group id="outer"><group id="inner"><field id="deep"/></group></group>
</section>
</system></config>"""})
    assert config_paths([root / "pkg"]) == [
        "mage_obsidian/navigation/retain",
        "mage_obsidian_frontend/outer/inner/deep",
        "mage_obsidian_frontend/speculation/plain",
    ]


def test_env_vars_from_engine_and_sample(docs_tree):
    root = docs_tree({
        "engine/src/cli/build.ts": "const c = process.env.MAGE_OBSIDIAN_BUILD_CONCURRENCY; process.env.NODE_ENV",
        "vite/.env.sample": "VITE_SERVER_HOST=\nVITE_SERVER_PORT=5173\n",
    })
    assert env_vars(root / "engine/src", root / "vite/.env.sample") == [
        "MAGE_OBSIDIAN_BUILD_CONCURRENCY", "VITE_SERVER_HOST", "VITE_SERVER_PORT"]


def test_undocumented_items_are_reported(docs_tree):
    root = docs_tree({"cli.md": "Run `mage-obsidian:frontend:config` to generate."})
    assert undocumented(["mage-obsidian:frontend:config", "mage-obsidian:cms:jit"], root / "cli.md") == ["mage-obsidian:cms:jit"]


TWIG_EXTENSION = """<?php
class MageObsidianExtension extends AbstractExtension
{
    public function getFunctions(): array
    {
        return [
            new TwigFunction(
                'script',
                fn(string $path): string => $this->scriptTag->module($path),
                ['is_safe' => ['html']]
            ),
            new TwigFunction('__', static fn(string $text): string => $text),
        ];
    }

    public function getFilters(): array
    {
        return [
            new TwigFilter('island_list', fn($value): string => $value, $markup),
        ];
    }
}
"""


def test_twig_helpers_are_read_from_extension_classes(docs_tree):
    root = docs_tree({
        "pkg/src/Model/Template/Extension/MageObsidianExtension.php": TWIG_EXTENSION,
        "pkg/src/Model/Template/EnvironmentFactory.php": "<?php new TwigFilter('escape', [A::class, 'escape']);",
        "pkg/src/Test/Unit/Model/Template/Extension/FakeExtension.php": "<?php new TwigFunction('only_in_tests', fn() => 1);",
    })
    assert twig_helpers([root / "pkg"]) == ["__", "island_list", "script"]


def test_twig_helpers_span_multiple_lines(docs_tree):
    root = docs_tree({"pkg/src/Model/Template/Extension/PriceExtension.php": "<?php\nnew TwigFilter(\n    'price',\n    fn() => 1\n);"})
    assert twig_helpers([root / "pkg"]) == ["price"]


def test_undocumented_twig_matches_names_inside_code_spans(docs_tree):
    root = docs_tree({"twig.md": "| `script(path)` | tag |\n| `value\\|number` | filter |\n| `__(text, ...args)` | i18n |\nPlain prose about island_list."})
    assert undocumented_twig(["__", "island_list", "number", "script"], root / "twig.md") == ["island_list"]


def test_undocumented_twig_does_not_match_longer_names(docs_tree):
    root = docs_tree({"twig.md": "`inline_style(css)` and `adopt_fragment_styles()`"})
    assert undocumented_twig(["style", "styles"], root / "twig.md") == ["style", "styles"]


def test_run_reports_twig_helpers_missing_from_both_languages(docs_tree):
    root = docs_tree({
        "framework/packages/twig/src/Model/Template/Extension/MageObsidianExtension.php": TWIG_EXTENSION,
        "storefront/packages/none/.keep": "",
        "framework/packages/js-package-utils/src/.keep": "",
        "framework/packages/component-modern-frontend/vite/.env.sample": "",
        "docs/reference/cli.md": "",
        "docs/reference/cli.es.md": "",
        "docs/reference/config-paths.md": "",
        "docs/reference/env.md": "",
        "docs/reference/twig.md": "`script(path)` `__(text)` `island_list`",
        "docs/reference/twig.es.md": "`script(path)`",
    })
    findings = run([str(root / "framework"), str(root / "storefront"), str(root / "docs")])
    assert findings == ["twig.es.md: __", "twig.es.md: island_list"]


def test_release_mismatches_compares_the_framework_version(docs_tree):
    root = docs_tree({
        "framework/packages/js-package-utils/package.json": '{"name": "mage-obsidian", "version": "4.6.2"}',
        "releases.yml": "releases:\n  framework: \"4.6.1\"\n  storefront: \"4.6.0\"\n",
    })
    assert release_mismatches(root / "framework", root / "releases.yml") == [
        "releases.yml: framework is 4.6.1 but packages/js-package-utils is 4.6.2"]


def test_release_mismatches_is_empty_when_versions_agree(docs_tree):
    root = docs_tree({
        "framework/packages/js-package-utils/package.json": '{"name": "mage-obsidian", "version": "4.6.2"}',
        "releases.yml": "releases:\n  framework: \"4.6.2\"\n",
    })
    assert release_mismatches(root / "framework", root / "releases.yml") == []


def test_run_includes_release_mismatches(docs_tree):
    root = docs_tree({
        "framework/packages/js-package-utils/src/.keep": "",
        "framework/packages/js-package-utils/package.json": '{"version": "4.6.2"}',
        "framework/packages/component-modern-frontend/vite/.env.sample": "",
        "storefront/packages/none/.keep": "",
        "docs/reference/cli.md": "",
        "docs/reference/config-paths.md": "",
        "docs/reference/env.md": "",
        "docs/reference/twig.md": "",
        "docs/reference/twig.es.md": "",
        "docs/data/releases.yml": "releases:\n  framework: \"4.5.0\"\n",
    })
    findings = run([str(root / "framework"), str(root / "storefront"), str(root / "docs")])
    assert "releases.yml: framework is 4.5.0 but packages/js-package-utils is 4.6.2" in findings
