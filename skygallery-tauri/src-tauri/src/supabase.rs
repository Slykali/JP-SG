// Supabase Service for Sky Gallery
use anyhow::{Result, Context};
use reqwest::Client;
use serde::{Deserialize, Serialize};
use serde_json::json;
use std::collections::HashMap;

#[derive(Debug, Clone)]
pub struct SupabaseService {
    url: String,
    key: String,
    client: Client,
}

#[derive(Debug, Serialize, Deserialize)]
pub struct LoginRequest {
    pub email: String,
    pub password: String,
}

#[derive(Debug, Serialize, Deserialize)]
pub struct SignupRequest {
    pub email: String,
    pub password: String,
    pub photographer_name: String,
    pub full_name: Option<String>,
}

#[derive(Debug, Serialize, Deserialize)]
pub struct User {
    pub id: String,
    pub email: String,
    pub photographer_name: Option<String>,
    pub full_name: Option<String>,
    pub role: Option<String>,
}

#[derive(Debug, Serialize, Deserialize)]
pub struct Photo {
    pub id: String,
    pub filename: String,
    pub url: String,
    pub airport: Option<String>,
    pub aircraft_model: Option<String>,
    pub airline: Option<String>,
    pub registration: Option<String>,
    pub status: String,
    pub created_at: String,
}

impl SupabaseService {
    pub fn new(url: String, key: String) -> Self {
        Self {
            url,
            key,
            client: Client::new(),
        }
    }

    pub async fn login(&self, email: String, password: String) -> Result<User> {
        let url = format!("{}/auth/v1/token?grant_type=password", self.url);
        
        let response = self
            .client
            .post(&url)
            .header("apikey", &self.key)
            .header("Content-Type", "application/json")
            .json(&json!({
                "email": email,
                "password": password
            }))
            .send()
            .await
            .context("Failed to send login request")?;

        if !response.status().is_success() {
            let error_text = response.text().await.unwrap_or_default();
            anyhow::bail!("Login failed: {}", error_text);
        }

        let auth_data: serde_json::Value = response
            .json()
            .await
            .context("Failed to parse login response")?;

        let user_id = auth_data["user"]["id"]
            .as_str()
            .context("No user ID in response")?
            .to_string();

        // Get user details from database
        let user = self.get_user(&user_id).await?;
        Ok(user)
    }

    pub async fn signup(&self, request: SignupRequest) -> Result<User> {
        // Sign up via Supabase Auth
        let url = format!("{}/auth/v1/signup", self.url);
        
        let response = self
            .client
            .post(&url)
            .header("apikey", &self.key)
            .header("Content-Type", "application/json")
            .json(&json!({
                "email": request.email,
                "password": request.password
            }))
            .send()
            .await
            .context("Failed to send signup request")?;

        if !response.status().is_success() {
            let error_text = response.text().await.unwrap_or_default();
            anyhow::bail!("Signup failed: {}", error_text);
        }

        let auth_data: serde_json::Value = response
            .json()
            .await
            .context("Failed to parse signup response")?;

        let user_id = auth_data["user"]["id"]
            .as_str()
            .context("No user ID in response")?
            .to_string();

        // Create user profile in database
        let profile_url = format!("{}/rest/v1/users", self.url);
        let profile_data = json!({
            "id": user_id,
            "email": request.email,
            "photographer_name": request.photographer_name,
            "full_name": request.full_name,
            "role": "user"
        });

        self.client
            .post(&profile_url)
            .header("apikey", &self.key)
            .header("Authorization", format!("Bearer {}", self.key))
            .header("Content-Type", "application/json")
            .header("Prefer", "return=representation")
            .json(&profile_data)
            .send()
            .await
            .context("Failed to create user profile")?;

        // Get created user
        let user = self.get_user(&user_id).await?;
        Ok(user)
    }

    pub async fn get_user(&self, user_id: &str) -> Result<User> {
        let url = format!("{}/rest/v1/users?id=eq.{}", self.url, user_id);
        
        let response = self
            .client
            .get(&url)
            .header("apikey", &self.key)
            .header("Authorization", format!("Bearer {}", self.key))
            .header("Content-Type", "application/json")
            .send()
            .await
            .context("Failed to get user")?;

        if !response.status().is_success() {
            anyhow::bail!("Failed to get user: {}", response.status());
        }

        let users: Vec<User> = response
            .json()
            .await
            .context("Failed to parse user response")?;

        users
            .into_iter()
            .next()
            .context("User not found")
    }

    pub async fn get_gallery(&self, limit: Option<usize>) -> Result<Vec<Photo>> {
        let limit = limit.unwrap_or(6);
        let url = format!(
            "{}/rest/v1/photos?status=eq.accepted&order=created_at.desc&limit={}",
            self.url, limit
        );

        let response = self
            .client
            .get(&url)
            .header("apikey", &self.key)
            .header("Authorization", format!("Bearer {}", self.key))
            .header("Content-Type", "application/json")
            .send()
            .await
            .context("Failed to get gallery")?;

        if !response.status().is_success() {
            anyhow::bail!("Failed to get gallery: {}", response.status());
        }

        let photos: Vec<Photo> = response
            .json()
            .await
            .context("Failed to parse gallery response")?;

        Ok(photos)
    }

    pub async fn upload_photo(
        &self,
        file_data: Vec<u8>,
        filename: String,
        metadata: HashMap<String, String>,
    ) -> Result<String> {
        // Upload to storage
        let storage_path = format!("pending/{}", filename);
        let url = format!("{}/storage/v1/object/photos/{}", self.url, storage_path);

        let response = self
            .client
            .post(&url)
            .header("apikey", &self.key)
            .header("Authorization", format!("Bearer {}", self.key))
            .header("Content-Type", "image/jpeg")
            .body(file_data)
            .send()
            .await
            .context("Failed to upload photo")?;

        if !response.status().is_success() {
            let error_text = response.text().await.unwrap_or_default();
            anyhow::bail!("Upload failed: {}", error_text);
        }

        // Get public URL
        let public_url = format!("{}/storage/v1/object/public/photos/{}", self.url, storage_path);

        // Create database record
        let photo_data = json!({
            "filename": filename,
            "storage_path": storage_path,
            "url": public_url,
            "status": "pending",
            "airport": metadata.get("airport").unwrap_or(&String::new()),
            "aircraft_model": metadata.get("aircraft_model").unwrap_or(&String::new()),
            "airline": metadata.get("airline").unwrap_or(&String::new()),
            "registration": metadata.get("registration").unwrap_or(&String::new()),
        });

        let db_url = format!("{}/rest/v1/photos", self.url);
        let response = self
            .client
            .post(&db_url)
            .header("apikey", &self.key)
            .header("Authorization", format!("Bearer {}", self.key))
            .header("Content-Type", "application/json")
            .header("Prefer", "return=representation")
            .json(&photo_data)
            .send()
            .await
            .context("Failed to create photo record")?;

        if !response.status().is_success() {
            let error_text = response.text().await.unwrap_or_default();
            anyhow::bail!("Failed to create photo record: {}", error_text);
        }

        let photo: Photo = response
            .json()
            .await
            .context("Failed to parse photo response")?;

        Ok(photo.id)
    }

    // ==============================
    // Photo Management
    // ==============================

    pub async fn get_pending_photos(&self) -> Result<Vec<Photo>> {
        let url = format!(
            "{}/rest/v1/photos?status=eq.pending&order=created_at.desc",
            self.url
        );

        let response = self
            .client
            .get(&url)
            .header("apikey", &self.key)
            .header("Authorization", format!("Bearer {}", self.key))
            .header("Content-Type", "application/json")
            .send()
            .await
            .context("Failed to get pending photos")?;

        if !response.status().is_success() {
            anyhow::bail!("Failed to get pending photos: {}", response.status());
        }

        let photos: Vec<Photo> = response
            .json()
            .await
            .context("Failed to parse pending photos")?;

        Ok(photos)
    }

    pub async fn get_accepted_photos(&self, airport: Option<String>) -> Result<Vec<Photo>> {
        let mut url = format!(
            "{}/rest/v1/photos?status=eq.accepted&order=created_at.desc",
            self.url
        );

        if let Some(airport) = airport {
            url = format!("{}&airport=eq.{}", url, airport);
        }

        let response = self
            .client
            .get(&url)
            .header("apikey", &self.key)
            .header("Authorization", format!("Bearer {}", self.key))
            .header("Content-Type", "application/json")
            .send()
            .await
            .context("Failed to get accepted photos")?;

        if !response.status().is_success() {
            anyhow::bail!("Failed to get accepted photos: {}", response.status());
        }

        let photos: Vec<Photo> = response
            .json()
            .await
            .context("Failed to parse accepted photos")?;

        Ok(photos)
    }

    pub async fn accept_photo(&self, photo_id: String, airport: Option<String>) -> Result<bool> {
        // Get photo data first
        let photo_url = format!("{}/rest/v1/photos?id=eq.{}", self.url, photo_id);
        let response = self
            .client
            .get(&photo_url)
            .header("apikey", &self.key)
            .header("Authorization", format!("Bearer {}", self.key))
            .send()
            .await
            .context("Failed to get photo")?;

        let photos: Vec<serde_json::Value> = response
            .json()
            .await
            .context("Failed to parse photo")?;

        if photos.is_empty() {
            anyhow::bail!("Photo not found");
        }

        let photo = &photos[0];
        let old_path = photo["storage_path"]
            .as_str()
            .context("No storage_path in photo")?;

        // Determine airport folder
        let final_airport = airport
            .or_else(|| photo["airport"].as_str().map(|s| s.to_string()))
            .unwrap_or_else(|| "GENEL".to_string());

        // Move file in storage
        let filename = old_path.split('/').last().unwrap_or("photo.jpg");
        let new_path = format!("accepted/{}/{}", final_airport, filename);

        // Download old file
        let download_url = format!("{}/storage/v1/object/photos/{}", self.url, old_path);
        let file_response = self
            .client
            .get(&download_url)
            .header("apikey", &self.key)
            .header("Authorization", format!("Bearer {}", self.key))
            .send()
            .await
            .context("Failed to download photo")?;

        let file_data = file_response
            .bytes()
            .await
            .context("Failed to read file data")?;

        // Upload to new location
        let upload_url = format!("{}/storage/v1/object/photos/{}", self.url, new_path);
        let upload_response = self
            .client
            .post(&upload_url)
            .header("apikey", &self.key)
            .header("Authorization", format!("Bearer {}", self.key))
            .header("Content-Type", "image/jpeg")
            .body(file_data.to_vec())
            .send()
            .await
            .context("Failed to upload to new location")?;

        if !upload_response.status().is_success() {
            anyhow::bail!("Failed to upload to new location");
        }

        // Delete old file
        let delete_url = format!("{}/storage/v1/object/photos/{}", self.url, old_path);
        self.client
            .delete(&delete_url)
            .header("apikey", &self.key)
            .header("Authorization", format!("Bearer {}", self.key))
            .send()
            .await
            .ok(); // Non-critical

        // Update database
        let public_url = format!("{}/storage/v1/object/public/photos/{}", self.url, new_path);
        let update_url = format!("{}/rest/v1/photos?id=eq.{}", self.url, photo_id);
        let update_data = json!({
            "status": "accepted",
            "airport": final_airport,
            "storage_path": new_path,
            "url": public_url,
        });

        let update_response = self
            .client
            .patch(&update_url)
            .header("apikey", &self.key)
            .header("Authorization", format!("Bearer {}", self.key))
            .header("Content-Type", "application/json")
            .header("Prefer", "return=representation")
            .json(&update_data)
            .send()
            .await
            .context("Failed to update photo")?;

        Ok(update_response.status().is_success())
    }

    pub async fn reject_photo(
        &self,
        photo_id: String,
        reason: String,
        message: Option<String>,
    ) -> Result<bool> {
        // Get photo data first
        let photo_url = format!("{}/rest/v1/photos?id=eq.{}", self.url, photo_id);
        let response = self
            .client
            .get(&photo_url)
            .header("apikey", &self.key)
            .header("Authorization", format!("Bearer {}", self.key))
            .send()
            .await
            .context("Failed to get photo")?;

        let photos: Vec<serde_json::Value> = response
            .json()
            .await
            .context("Failed to parse photo")?;

        if photos.is_empty() {
            anyhow::bail!("Photo not found");
        }

        let photo = &photos[0];
        let old_path = photo["storage_path"]
            .as_str()
            .context("No storage_path in photo")?;

        // Move file in storage
        let filename = old_path.split('/').last().unwrap_or("photo.jpg");
        let new_path = format!("rejected/{}", filename);

        // Download old file
        let download_url = format!("{}/storage/v1/object/photos/{}", self.url, old_path);
        let file_response = self
            .client
            .get(&download_url)
            .header("apikey", &self.key)
            .header("Authorization", format!("Bearer {}", self.key))
            .send()
            .await
            .context("Failed to download photo")?;

        let file_data = file_response
            .bytes()
            .await
            .context("Failed to read file data")?;

        // Upload to new location
        let upload_url = format!("{}/storage/v1/object/photos/{}", self.url, new_path);
        let upload_response = self
            .client
            .post(&upload_url)
            .header("apikey", &self.key)
            .header("Authorization", format!("Bearer {}", self.key))
            .header("Content-Type", "image/jpeg")
            .body(file_data.to_vec())
            .send()
            .await
            .context("Failed to upload to new location")?;

        if !upload_response.status().is_success() {
            anyhow::bail!("Failed to upload to new location");
        }

        // Delete old file
        let delete_url = format!("{}/storage/v1/object/photos/{}", self.url, old_path);
        self.client
            .delete(&delete_url)
            .header("apikey", &self.key)
            .header("Authorization", format!("Bearer {}", self.key))
            .send()
            .await
            .ok(); // Non-critical

        // Update database
        let public_url = format!("{}/storage/v1/object/public/photos/{}", self.url, new_path);
        let update_url = format!("{}/rest/v1/photos?id=eq.{}", self.url, photo_id);
        let update_data = json!({
            "status": "rejected",
            "storage_path": new_path,
            "url": public_url,
            "rejection_reason": reason,
            "rejection_message": message.unwrap_or_default(),
        });

        let update_response = self
            .client
            .patch(&update_url)
            .header("apikey", &self.key)
            .header("Authorization", format!("Bearer {}", self.key))
            .header("Content-Type", "application/json")
            .header("Prefer", "return=representation")
            .json(&update_data)
            .send()
            .await
            .context("Failed to update photo")?;

        Ok(update_response.status().is_success())
    }

    pub async fn get_airports(&self) -> Result<Vec<String>> {
        let url = format!(
            "{}/rest/v1/photos?status=eq.accepted&select=airport",
            self.url
        );

        let response = self
            .client
            .get(&url)
            .header("apikey", &self.key)
            .header("Authorization", format!("Bearer {}", self.key))
            .header("Content-Type", "application/json")
            .send()
            .await
            .context("Failed to get airports")?;

        if !response.status().is_success() {
            anyhow::bail!("Failed to get airports: {}", response.status());
        }

        let photos: Vec<serde_json::Value> = response
            .json()
            .await
            .context("Failed to parse airports")?;

        let mut airports: std::collections::HashSet<String> = std::collections::HashSet::new();
        for photo in photos {
            if let Some(airport) = photo["airport"].as_str() {
                if !airport.is_empty() {
                    airports.insert(airport.to_string());
                }
            }
        }

        let mut airports_vec: Vec<String> = airports.into_iter().collect();
        airports_vec.sort();
        Ok(airports_vec)
    }

    // ==============================
    // Notifications
    // ==============================
}

#[derive(Debug, Serialize, Deserialize)]
pub struct Notification {
        pub id: String,
        pub user_id: String,
        pub notification_type: String,
        pub title: String,
        pub message: String,
        pub is_read: bool,
        pub created_at: String,
    }

impl SupabaseService {
    pub async fn get_notifications(&self, user_id: String, unread_only: bool) -> Result<Vec<Notification>> {
        let mut url = format!(
            "{}/rest/v1/notifications?user_id=eq.{}&order=created_at.desc",
            self.url, user_id
        );

        if unread_only {
            url = format!("{}&is_read=eq.false", url);
        }

        let response = self
            .client
            .get(&url)
            .header("apikey", &self.key)
            .header("Authorization", format!("Bearer {}", self.key))
            .header("Content-Type", "application/json")
            .send()
            .await
            .context("Failed to get notifications")?;

        if !response.status().is_success() {
            anyhow::bail!("Failed to get notifications: {}", response.status());
        }

        let notifications: Vec<Notification> = response
            .json()
            .await
            .context("Failed to parse notifications")?;

        Ok(notifications)
    }

    pub async fn mark_notification_read(&self, notification_id: String) -> Result<bool> {
        let url = format!("{}/rest/v1/notifications?id=eq.{}", self.url, notification_id);
        let update_data = json!({ "is_read": true });

        let response = self
            .client
            .patch(&url)
            .header("apikey", &self.key)
            .header("Authorization", format!("Bearer {}", self.key))
            .header("Content-Type", "application/json")
            .json(&update_data)
            .send()
            .await
            .context("Failed to mark notification read")?;

        Ok(response.status().is_success())
    }

    pub async fn mark_all_notifications_read(&self, user_id: String) -> Result<bool> {
        let url = format!(
            "{}/rest/v1/notifications?user_id=eq.{}&is_read=eq.false",
            self.url, user_id
        );
        let update_data = json!({ "is_read": true });

        let response = self
            .client
            .patch(&url)
            .header("apikey", &self.key)
            .header("Authorization", format!("Bearer {}", self.key))
            .header("Content-Type", "application/json")
            .json(&update_data)
            .send()
            .await
            .context("Failed to mark all notifications read")?;

        Ok(response.status().is_success())
    }

    // ==============================
    // Global Alerts
    // ==============================
}

#[derive(Debug, Serialize, Deserialize)]
pub struct GlobalAlert {
        pub id: String,
        pub title: String,
        pub message: String,
        pub level: String,
        pub is_active: bool,
        pub created_at: String,
    }

impl SupabaseService {
    pub async fn get_active_global_alerts(&self) -> Result<Vec<GlobalAlert>> {
        let url = format!(
            "{}/rest/v1/global_alerts?is_active=eq.true&order=created_at.desc",
            self.url
        );

        let response = self
            .client
            .get(&url)
            .header("apikey", &self.key)
            .header("Authorization", format!("Bearer {}", self.key))
            .header("Content-Type", "application/json")
            .send()
            .await
            .context("Failed to get global alerts")?;

        if !response.status().is_success() {
            anyhow::bail!("Failed to get global alerts: {}", response.status());
        }

        let alerts: Vec<GlobalAlert> = response
            .json()
            .await
            .context("Failed to parse global alerts")?;

        Ok(alerts)
    }
}
