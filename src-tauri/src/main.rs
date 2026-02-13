// Prevents additional console window on Windows in release
#![cfg_attr(not(debug_assertions), windows_subsystem = "windows")]

use std::process::{Command, Child};
use std::thread;
use std::time::Duration;

fn main() {
    // Start the Streamlit server in a separate thread
    thread::spawn(|| {
        start_streamlit_server();
    });

    // Give the server time to start
    thread::sleep(Duration::from_secs(3));

    // Build the Tauri application
    tauri::Builder::default()
        .run(tauri::generate_context!())
        .expect("error while running tauri application");
}

fn start_streamlit_server() -> Option<Child> {
    #[cfg(target_os = "windows")]
    {
        // On Windows, use the bundled Python and Streamlit
        let resource_dir = std::env::current_exe()
            .ok()?
            .parent()?
            .to_path_buf();

        let python_exe = resource_dir.join("binaries").join("python").join("python.exe");
        let app_dir = resource_dir.parent()?.parent()?;
        let streamlit_app = app_dir.join("app").join("app.py");

        println!("Starting Streamlit server...");
        println!("Python: {:?}", python_exe);
        println!("App: {:?}", streamlit_app);

        let child = Command::new(python_exe)
            .args(&[
                "-m",
                "streamlit",
                "run",
                streamlit_app.to_str()?,
                "--server.port=8501",
                "--server.headless=true",
                "--browser.gatherUsageStats=false",
            ])
            .spawn()
            .ok()?;

        Some(child)
    }

    #[cfg(not(target_os = "windows"))]
    {
        // On macOS/Linux, assume Python is in PATH
        let child = Command::new("python3")
            .args(&[
                "-m",
                "streamlit",
                "run",
                "app/app.py",
                "--server.port=8501",
                "--server.headless=true",
                "--browser.gatherUsageStats=false",
            ])
            .spawn()
            .ok()?;

        Some(child)
    }
}
