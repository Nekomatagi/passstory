#![cfg_attr(not(debug_assertions), windows_subsystem = "windows")]

use arboard::Clipboard;
use std::{
    sync::{Arc, Mutex},
    thread,
    time::Duration,
};
use tauri::{Manager, RunEvent, State};

/// How long copied words may stay on the clipboard.
const CLEAR_AFTER: Duration = Duration::from_secs(60);

#[derive(Default)]
struct Clip {
    board: Option<Clipboard>,
    /// The words we last copied, until they are cleared.
    secret: Option<String>,
    /// Goes up on every copy, so an old timer never clears a newer copy early.
    turn: u64,
}

#[derive(Default, Clone)]
struct Shared(Arc<Mutex<Clip>>);

impl Clip {
    fn copy(&mut self, text: String, secret: bool) -> Result<u64, arboard::Error> {
        if self.board.is_none() {
            self.board = Some(Clipboard::new()?);
        }
        let set = self.board.as_mut().unwrap().set();
        // Keep the words out of Win+V history and cloud sync.
        #[cfg(windows)]
        let set = {
            use arboard::SetExtWindows;
            if secret { set.exclude_from_monitoring() } else { set }
        };
        set.text(text.as_str())?;
        self.secret = secret.then_some(text);
        self.turn += 1;
        Ok(self.turn)
    }

    /// Clears the clipboard only if our words are still on it, so nothing else you copied is lost.
    fn clear_secret(&mut self) {
        if let (Some(words), Some(board)) = (self.secret.take(), self.board.as_mut()) {
            if board.get_text().is_ok_and(|now| now == words) {
                let _ = board.clear();
            }
        }
    }
}

#[tauri::command]
fn copy_text(text: String, secret: bool, shared: State<'_, Shared>) -> Result<(), String> {
    let mut clip = shared.0.lock().map_err(|e| e.to_string())?;
    let turn = clip.copy(text, secret).map_err(|e| e.to_string())?;
    drop(clip);
    if secret {
        let shared = shared.inner().clone();
        thread::spawn(move || {
            thread::sleep(CLEAR_AFTER);
            if let Ok(mut clip) = shared.0.lock() {
                if clip.turn == turn {
                    clip.clear_secret();
                }
            }
        });
    }
    Ok(())
}

fn main() {
    tauri::Builder::default()
        .manage(Shared::default())
        .invoke_handler(tauri::generate_handler![copy_text])
        .build(tauri::generate_context!())
        .expect("PassStory could not start")
        .run(|app, event| {
            if let RunEvent::Exit = event {
                if let Ok(mut clip) = app.state::<Shared>().0.lock() {
                    clip.clear_secret();
                }
            }
        });
}
