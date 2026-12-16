from docs_checks import phrases
from docs_checks.phrases import BANNED, find_banned, find_banned_in_data, find_mirror_links, find_published_data


def test_a_banned_phrase_in_the_build_is_reported(docs_tree):
    site = docs_tree({"why/comparison/index.html": "<td>Maturity</td><td>Pre-1.0</td>"})
    assert find_banned(site, ["Pre-1.0"], {}) == ["why/comparison/index.html: Pre-1.0"]


def test_banned_phrase_allowed_only_in_listed_path(docs_tree):
    site = docs_tree({
        "project/changelog/index.html": "packages were independently versioned until 4.0",
        "index.html": "independently versioned",
    })
    allowed = {"independently versioned": ["project/changelog/index.html"]}
    assert find_banned(site, ["independently versioned"], allowed) == ["index.html: independently versioned"]


def test_matching_ignores_case_and_html_tags(docs_tree):
    site = docs_tree({"x/index.html": "<p>Ready <b>to</b> try</p>"})
    assert find_banned(site, ["ready to try"], {}) == ["x/index.html: ready to try"]


def test_mirror_urls_are_allowed_only_in_the_package_map(docs_tree):
    site = docs_tree({
        "reference/packages/index.html": '<a href="https://github.com/mage-obsidian/module-catalog">x</a>',
        "guides/index.html": '<a href="https://github.com/mage-obsidian/module-catalog/blob/master/README.md">x</a>'
                             '<a href="https://github.com/mage-obsidian/framework">y</a>'
                             '<a href="https://github.com/mage-obsidian/theme-default">z</a>',
    })
    assert find_mirror_links(site, ["module-catalog"], ["reference/packages/index.html"]) == [
        "guides/index.html: github.com/mage-obsidian/module-catalog"]


def test_matching_decodes_html_entities(docs_tree):
    site = docs_tree({"x/index.html": "<p>Ready&nbsp;to&#32;try</p>"})
    assert find_banned(site, ["ready to try"], {}) == ["x/index.html: ready to try"]


INTERNAL_TERMS = [
    "openspec", "release/4.", "candidategate", "releaseline", "hotfix-sync", "release-exit-gate",
    "golden cell", "celda dorada", "maintainer fleet", "zento-matrix", "storefront-verification",
    "not tagged yet", "aún no tiene tag", "integration tree", "changes merged", "cambios fusionados",
]


def test_every_internal_process_term_is_banned():
    assert [term for term in INTERNAL_TERMS if term not in BANNED] == []


def test_internal_terms_in_a_built_page_are_reported(docs_tree):
    site = docs_tree({
        "project/versioning/index.html": "<p>Work lands on the <code>release/4.5</code> branch</p>",
        "project/roadmap/index.html": "<p>The <b>Golden</b> Cell passed</p>",
    })
    assert find_banned(site, BANNED, {}) == [
        "project/roadmap/index.html: golden cell",
        "project/versioning/index.html: release/4.",
    ]


def test_internal_terms_in_a_data_file_are_reported(docs_tree):
    data = docs_tree({
        "roadmap.yml": 'en: {text: "13 of 15 changes merged"}\n',
        "verification.yml": 'source: "zento-matrix-suite, theme-default ^4.2"\n',
        "clean.yaml": 'source: "compatibility matrix"\n',
    })
    assert find_banned_in_data(data, BANNED) == [
        f"{data.name}/roadmap.yml: changes merged",
        f"{data.name}/verification.yml: zento-matrix",
    ]


def test_a_missing_data_directory_has_no_findings(tmp_path):
    assert find_banned_in_data(tmp_path / "absent", BANNED) == []


def test_raw_data_files_in_the_build_are_reported(docs_tree):
    site = docs_tree({
        "data/roadmap.yml": "milestones: []",
        "data/nested/verification.yaml": "verifications: {}",
        "index.html": "<p>home</p>",
    })
    assert find_published_data(site) == [
        "data/nested/verification.yaml: raw data file published",
        "data/roadmap.yml: raw data file published",
    ]


def test_a_build_without_raw_data_has_no_findings(docs_tree):
    assert find_published_data(docs_tree({"index.html": "<p>home</p>"})) == []


def test_run_on_a_clean_site_has_no_findings(docs_tree):
    site = docs_tree({"index.html": "<p>clean</p>"})
    assert phrases.run([str(site), str(site / "absent")]) == []


def test_run_reports_a_data_file_next_to_a_clean_site(tmp_path):
    site = tmp_path / "site"
    data = tmp_path / "docs" / "data"
    site.mkdir()
    data.mkdir(parents=True)
    (site / "index.html").write_text("<p>clean</p>", encoding="utf-8")
    (data / "roadmap.yml").write_text("text: not tagged yet", encoding="utf-8")
    assert phrases.run([str(site), str(data)]) == ["data/roadmap.yml: not tagged yet"]
