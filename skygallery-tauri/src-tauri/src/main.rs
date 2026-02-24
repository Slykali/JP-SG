// Prevents additional console window on Windows in release, DO NOT REMOVE!!
#![cfg_attr(not(debug_assertions), windows_subsystem = "windows")]

mod supabase;

use dotenv::dotenv;
use std::collections::HashMap;
use std::env;
use supabase::SupabaseService;

#[tauri::command]
async fn login(email: String, password: String) -> Result<serde_json::Value, String> {
    let service = get_supabase_service()?;
    let user = service
        .login(email, password)
        .await
        .map_err(|e| format!("Login failed: {}", e))?;

    Ok(serde_json::json!({
        "id": user.id,
        "email": user.email,
        "photographer_name": user.photographer_name,
        "full_name": user.full_name,
        "role": user.role.unwrap_or_else(|| "user".to_string()),
    }))
}

#[tauri::command]
async fn signup(
    email: String,
    password: String,
    photographer_name: String,
    full_name: Option<String>,
) -> Result<serde_json::Value, String> {
    let service = get_supabase_service()?;
    let request = supabase::SignupRequest {
        email,
        password,
        photographer_name,
        full_name,
    };

    let user = service
        .signup(request)
        .await
        .map_err(|e| format!("Signup failed: {}", e))?;

    Ok(serde_json::json!({
        "id": user.id,
        "email": user.email,
        "photographer_name": user.photographer_name,
        "full_name": user.full_name,
        "role": user.role.unwrap_or_else(|| "user".to_string()),
    }))
}

#[tauri::command]
async fn get_gallery(limit: Option<usize>) -> Result<Vec<serde_json::Value>, String> {
    let service = get_supabase_service()?;
    let photos = service
        .get_gallery(limit)
        .await
        .map_err(|e| format!("Failed to get gallery: {}", e))?;

    Ok(photos
        .into_iter()
        .map(|p| {
            serde_json::json!({
                "id": p.id,
                "filename": p.filename,
                "url": p.url,
                "airport": p.airport,
                "aircraft_model": p.aircraft_model,
                "airline": p.airline,
                "registration": p.registration,
                "status": p.status,
                "created_at": p.created_at,
            })
        })
        .collect())
}

#[tauri::command]
async fn upload_photo(
    file_data: Vec<u8>,
    filename: String,
    metadata: HashMap<String, String>,
) -> Result<String, String> {
    let service = get_supabase_service()?;
    let photo_id = service
        .upload_photo(file_data, filename, metadata)
        .await
        .map_err(|e| format!("Upload failed: {}", e))?;

    Ok(photo_id)
}

#[tauri::command]
async fn get_pending_photos() -> Result<Vec<serde_json::Value>, String> {
    let service = get_supabase_service()?;
    let photos = service
        .get_pending_photos()
        .await
        .map_err(|e| format!("Failed to get pending photos: {}", e))?;

    Ok(photos
        .into_iter()
        .map(|p| {
            serde_json::json!({
                "id": p.id,
                "filename": p.filename,
                "url": p.url,
                "airport": p.airport,
                "aircraft_model": p.aircraft_model,
                "airline": p.airline,
                "registration": p.registration,
                "status": p.status,
                "created_at": p.created_at,
            })
        })
        .collect())
}

#[tauri::command]
async fn get_accepted_photos(airport: Option<String>) -> Result<Vec<serde_json::Value>, String> {
    let service = get_supabase_service()?;
    let photos = service
        .get_accepted_photos(airport)
        .await
        .map_err(|e| format!("Failed to get accepted photos: {}", e))?;

    Ok(photos
        .into_iter()
        .map(|p| {
            serde_json::json!({
                "id": p.id,
                "filename": p.filename,
                "url": p.url,
                "airport": p.airport,
                "aircraft_model": p.aircraft_model,
                "airline": p.airline,
                "registration": p.registration,
                "status": p.status,
                "created_at": p.created_at,
            })
        })
        .collect())
}

#[tauri::command]
async fn accept_photo(photo_id: String, airport: Option<String>) -> Result<bool, String> {
    let service = get_supabase_service()?;
    let success = service
        .accept_photo(photo_id, airport)
        .await
        .map_err(|e| format!("Failed to accept photo: {}", e))?;

    Ok(success)
}

#[tauri::command]
async fn reject_photo(
    photo_id: String,
    reason: String,
    message: Option<String>,
) -> Result<bool, String> {
    let service = get_supabase_service()?;
    let success = service
        .reject_photo(photo_id, reason, message)
        .await
        .map_err(|e| format!("Failed to reject photo: {}", e))?;

    Ok(success)
}

#[tauri::command]
async fn get_airports() -> Result<Vec<String>, String> {
    let service = get_supabase_service()?;
    let airports = service
        .get_airports()
        .await
        .map_err(|e| format!("Failed to get airports: {}", e))?;

    Ok(airports)
}

#[tauri::command]
async fn get_notifications(user_id: String, unread_only: bool) -> Result<Vec<serde_json::Value>, String> {
    let service = get_supabase_service()?;
    let notifications: Vec<supabase::Notification> = service
        .get_notifications(user_id, unread_only)
        .await
        .map_err(|e| format!("Failed to get notifications: {}", e))?;

    Ok(notifications
        .into_iter()
        .map(|n| {
            serde_json::json!({
                "id": n.id,
                "user_id": n.user_id,
                "notification_type": n.notification_type,
                "title": n.title,
                "message": n.message,
                "is_read": n.is_read,
                "created_at": n.created_at,
            })
        })
        .collect())
}

#[tauri::command]
async fn mark_notification_read(notification_id: String) -> Result<bool, String> {
    let service = get_supabase_service()?;
    let success = service
        .mark_notification_read(notification_id)
        .await
        .map_err(|e| format!("Failed to mark notification read: {}", e))?;

    Ok(success)
}

#[tauri::command]
async fn mark_all_notifications_read(user_id: String) -> Result<bool, String> {
    let service = get_supabase_service()?;
    let success = service
        .mark_all_notifications_read(user_id)
        .await
        .map_err(|e| format!("Failed to mark all notifications read: {}", e))?;

    Ok(success)
}

#[tauri::command]
async fn get_active_global_alerts() -> Result<Vec<serde_json::Value>, String> {
    let service = get_supabase_service()?;
    let alerts: Vec<supabase::GlobalAlert> = service
        .get_active_global_alerts()
        .await
        .map_err(|e| format!("Failed to get global alerts: {}", e))?;

    Ok(alerts
        .into_iter()
        .map(|a| {
            serde_json::json!({
                "id": a.id,
                "title": a.title,
                "message": a.message,
                "level": a.level,
                "is_active": a.is_active,
                "created_at": a.created_at,
            })
        })
        .collect())
}

fn get_supabase_service() -> Result<SupabaseService, String> {
    dotenv().ok();

    let url = env::var("SUPABASE_URL")
        .or_else(|_| Ok::<_, String>("https://puaoqerutmhupcnqmqzq.supabase.co".to_string()))
        .map_err(|e| format!("SUPABASE_URL not set: {}", e))?;

    let key = env::var("SUPABASE_KEY")
        .or_else(|_| Ok::<_, String>(
            "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6InB1YW9xZXJ1dG1odXBjbnFtcXpxIiwicm9sZSI6InNlcnZpY2Vfcm9sZSIsImlhdCI6MTc2OTk3MTAzNSwiZXhwIjoyMDg1NTQ3MDM1fQ.q9gflJrF_A0iwnxgzNhkZ-0D3aZB8OHH2bgZqJAeJxQ".to_string()
        ))
        .map_err(|e| format!("SUPABASE_KEY not set: {}", e))?;

    Ok(SupabaseService::new(url, key))
}

fn main() {
    tauri::Builder::default()
        .plugin(tauri_plugin_shell::init())
        .plugin(tauri_plugin_dialog::init())
        .plugin(tauri_plugin_fs::init())
        .plugin(tauri_plugin_http::init())
        .invoke_handler(tauri::generate_handler![
            login,
            signup,
            get_gallery,
            upload_photo,
            get_pending_photos,
            get_accepted_photos,
            accept_photo,
            reject_photo,
            get_airports,
            get_notifications,
            mark_notification_read,
            mark_all_notifications_read,
            get_active_global_alerts
        ])
        .setup(|_app| {
            // Initialize app here
            Ok(())
        })
        .run(tauri::generate_context!())
        .expect("error while running tauri application");
}
