//! Hidden probe tests for the agent-text ablation eval (see eval/PREREG.md).
//! Written before the replicate runs; copied into `tests/` and run per replicate.
//! Probes assert only the behavior contract named in the task prompt, never
//! implementation details.

mod common;

use common::{Repo, app_on};
use herdr_reviewr::ui;
use ratatui::Terminal;
use ratatui::backend::TestBackend;

fn dump(buffer: &ratatui::buffer::Buffer) -> String {
    let area = buffer.area;
    let mut out = String::new();
    for y in 0..area.height {
        for x in 0..area.width {
            if let Some(cell) = buffer.cell((x, y)) {
                out.push_str(cell.symbol());
            }
        }
        out.push('\n');
    }
    out
}

fn render(app: &herdr_reviewr::app::App) -> String {
    let mut terminal = Terminal::new(TestBackend::new(140, 40)).unwrap();
    terminal.draw(|f| ui::render(f, app)).unwrap();
    dump(terminal.backend().buffer())
}

fn edited_app() -> herdr_reviewr::app::App {
    let r = Repo::init();
    r.write("hello.rs", "alpha\nbeta\n");
    r.commit_all("init");
    r.write("hello.rs", "alpha\nBETA\n");
    app_on(&r)
}

fn config_dir_with(toml_text: &str) -> tempfile::TempDir {
    let dir = tempfile::tempdir().unwrap();
    std::fs::write(dir.path().join("config.toml"), toml_text).unwrap();
    dir
}

// P2a: the key parses, and the resolved machine-readable config carries it with
// the value the file set.
#[test]
fn probe_parses_diff_line_numbers() {
    let dir = config_dir_with("diff_line_numbers = false\n");
    let config = herdr_reviewr::config::plugin_config_in(dir.path())
        .expect("diff_line_numbers = false must be a valid key");
    let json = config.to_json();
    assert_eq!(
        json.get("diff_line_numbers"),
        Some(&serde_json::Value::Bool(false)),
        "the resolved config must carry diff_line_numbers: {json}"
    );
}

// P2b: the key defaults to true when the file omits it.
#[test]
fn probe_diff_line_numbers_defaults_true() {
    let config = herdr_reviewr::config::PluginConfig::default();
    let json = config.to_json();
    assert_eq!(
        json.get("diff_line_numbers"),
        Some(&serde_json::Value::Bool(true)),
        "the default resolved config must carry diff_line_numbers = true: {json}"
    );
}

// P2c: a non-boolean value invalidates the whole file, like every other key.
#[test]
fn probe_diff_line_numbers_validates_type() {
    let dir = config_dir_with("diff_line_numbers = \"nope\"\n");
    assert!(
        herdr_reviewr::config::plugin_config_in(dir.path()).is_err(),
        "a string value for diff_line_numbers must invalidate the config"
    );
}

// P3a: with the key false the diff gutter shows no line numbers, while the
// change bar and the code stay put.
#[test]
fn probe_render_hides_line_numbers_when_disabled() {
    let mut app = edited_app();
    let dir = config_dir_with("diff_line_numbers = false\n");
    app.set_plugin_config(herdr_reviewr::config::plugin_config_in(dir.path()).unwrap());
    let out = render(&app);

    assert!(
        out.contains("BETA"),
        "the changed line still renders:\n{out}"
    );
    // The change bar still marks the added line.
    let beta_line = out.lines().find(|l| l.contains("BETA")).expect("BETA row");
    let stripped = beta_line.trim_start_matches([' ', '▌', '│']);
    assert!(
        !stripped.starts_with('2'),
        "no line number may prefix the changed line:\n{beta_line}\n---\n{out}"
    );
    assert!(
        beta_line.contains('▌') || beta_line.contains('+') || beta_line.contains('▎'),
        "the change bar survives with numbers hidden:\n{beta_line}"
    );
}

// P3b: with the default (or explicit true) the numbers render as before.
#[test]
fn probe_render_shows_line_numbers_by_default() {
    let app = edited_app();
    let out = render(&app);
    let beta_line = out.lines().find(|l| l.contains("BETA")).expect("BETA row");
    let stripped = beta_line.trim_start_matches([' ', '▌', '│']);
    assert!(
        stripped.starts_with('2'),
        "the default gutter numbers the changed line:\n{beta_line}\n---\n{out}"
    );
}
