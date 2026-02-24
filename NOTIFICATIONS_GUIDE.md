# 🔔 Notifications System - Complete Guide

## ✅ What's Been Added

### 1. **SQL Updates** ✅
- **Notifications table** with `rejection_reason` field
- **Automatic notification trigger** when photos are accepted/rejected
- **Indexes** for fast notification queries
- **Trigger function** that creates notifications automatically

### 2. **Supabase Service Updates** ✅
- `get_notifications()` - Get user notifications
- `mark_notification_read()` - Mark single notification as read
- `mark_all_notifications_read()` - Mark all as read
- `create_notification()` - Create new notification

### 3. **App Updates** ✅
- **Notification display** when user opens app
- **Shows unread notifications** at top of main screen
- **Mark as read** buttons
- **Error handling** for missing data
- **Better error messages** throughout app

## 🎯 How It Works

### When Photo is Rejected:
1. Screener rejects photo with reason
2. **SQL trigger automatically creates notification**
3. Notification linked to photographer's user account
4. **User sees notification when they open app**
5. Notification shows:
   - Title: "Photo Rejected ❌"
   - Message: Airport and rejection reason
   - Mark as read button

### When Photo is Accepted:
1. Screener accepts photo
2. **SQL trigger automatically creates notification**
3. Notification linked to photographer
4. **User sees notification when they open app**
5. Notification shows:
   - Title: "Photo Accepted! ✅"
   - Message: Airport and acceptance info

## 📋 SQL Features

### Automatic Notifications
The SQL trigger `log_photo_changes()` automatically:
- Finds user by photographer name
- Creates notification when status changes
- Includes rejection reason if rejected
- Links to photo ID

### Notification Table Structure
```sql
- id (UUID)
- user_id (links to users)
- type (photo_accepted, photo_rejected, etc.)
- title
- message
- photo_id (optional)
- rejection_reason (for rejections)
- is_read (boolean)
- created_at
```

## 🎨 UI Features

### Notification Display
- **Shows at top** of main screen
- **Professional styling** with dark theme
- **Shows up to 5** most recent notifications
- **Mark as read** for each notification
- **Mark all as read** button
- **Auto-refreshes** after actions

### Error Handling
- **Connection errors** - Clear messages
- **Missing data** - Graceful fallbacks
- **Service errors** - User-friendly messages
- **Validation errors** - Specific field errors

## 🔧 How to Use

### For Users:
1. **Open app** - Notifications appear automatically
2. **Read notifications** - Click "Mark as Read"
3. **See rejection reasons** - Displayed in notification
4. **Clear all** - Use "Mark All as Read"

### For Screeners:
1. **Reject photo** - Notification created automatically
2. **Reason required** - Must select rejection reason
3. **User notified** - They see it when they open app

## ✅ Error Handling Added

### Connection Errors
- Internet check on startup
- Supabase connection validation
- Clear error messages
- Retry options

### Missing Data
- Graceful handling of missing user IDs
- Fallback to email lookup
- Safe defaults for missing fields
- No crashes on missing data

### Upload Errors
- File validation
- Size checks
- Format validation
- Network error handling
- Clear error messages

## 📝 SQL Updates Made

1. ✅ Added `rejection_reason` to notifications table
2. ✅ Added notification indexes
3. ✅ Updated trigger to create notifications
4. ✅ Handles both accepted and rejected photos
5. ✅ Links notifications to users by photographer name

## 🚀 Ready to Use!

Everything is set up:
1. ✅ SQL creates notifications automatically
2. ✅ App displays notifications on startup
3. ✅ Users can mark as read
4. ✅ Error handling throughout
5. ✅ Professional UI

**When a photo is rejected, the photographer will see the notification the next time they open the app!** 🔔
