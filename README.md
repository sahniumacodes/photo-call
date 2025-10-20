# Mobile Calling App

A full-stack mobile calling application built with React Native (Expo) for the frontend and FastAPI + MongoDB for the backend.

## Features

- **Contact List**: Scrollable list of contacts with large round photos, names, and phone numbers
- **Phone Calling**: Tap contact photos to initiate phone calls with confirmation modal
- **Create Contact**: Add new contacts with name, phone number, and photo (camera or gallery)
- **Contact Details**: View individual contact details with larger photo and call/delete options
- **Form Validation**: Name required, phone number format validation
- **Image Picker**: Choose photos from gallery or take new photos with camera
- **Base64 Storage**: Images stored as base64 strings in MongoDB

## Tech Stack

### Frontend
- React Native with Expo (managed workflow)
- TypeScript
- Expo Router for navigation
- Axios for API calls
- Expo Image Picker for camera/gallery access
- React Native StyleSheet for styling

### Backend
- FastAPI (Python)
- Motor (Async MongoDB driver)
- Pydantic for data validation
- MongoDB for data storage

## Project Structure

```
/app
├── backend/
│   ├── server.py          # FastAPI server with REST API endpoints
│   ├── requirements.txt   # Python dependencies
│   └── .env              # Environment variables (MONGO_URL, DB_NAME)
├── frontend/
│   ├── app/              # Expo Router app directory
│   │   ├── index.tsx     # Contact list screen
│   │   ├── create.tsx    # Create contact screen
│   │   ├── contact/[id].tsx  # Contact detail screen
│   │   └── _layout.tsx   # Root layout with navigation
│   ├── package.json      # Node dependencies
│   └── .env              # Frontend environment variables
└── README.md
```

## API Endpoints

### Backend API (Port 8001)

All endpoints are prefixed with `/api`:

- `GET /api/contacts` - List all contacts
- `GET /api/contacts/{id}` - Get single contact
- `POST /api/contacts` - Create new contact
  ```json
  {
    "name": "John Doe",
    "phone": "+1-555-0101",
    "photoBase64": "data:image/jpeg;base64,..."
  }
  ```
- `PUT /api/contacts/{id}` - Update contact
- `DELETE /api/contacts/{id}` - Delete contact
- `POST /api/contacts/seed` - Seed database with 5 sample contacts

### Contact Schema

```json
{
  "id": "string",
  "name": "string",
  "phone": "string",
  "photoBase64": "string",
  "createdAt": "string (ISO 8601)"
}
```

## Setup Instructions

### Prerequisites
- Node.js and yarn
- Python 3.8+
- MongoDB
- Expo Go app on your mobile device

### Backend Setup

1. Navigate to backend directory:
```bash
cd /app/backend
```

2. Install Python dependencies:
```bash
pip install -r requirements.txt
```

3. Set environment variables in `.env`:
```
MONGO_URL=mongodb://localhost:27017
DB_NAME=test_database
```

4. Start the FastAPI server:
```bash
uvicorn server:app --host 0.0.0.0 --port 8001 --reload
```

5. Seed the database (optional):
```bash
curl -X POST http://localhost:8001/api/contacts/seed
```

### Frontend Setup

1. Navigate to frontend directory:
```bash
cd /app/frontend
```

2. Install dependencies:
```bash
yarn install
```

3. Set environment variables in `.env`:
```
EXPO_PUBLIC_BACKEND_URL=your_backend_url
```

4. Start Expo:
```bash
yarn start
```

5. Scan QR code with Expo Go app on your mobile device

## Features in Detail

### Contact List Screen
- Displays all contacts in a scrollable FlatList
- Each contact card shows:
  - Large round photo (128x128)
  - Name in large, bold font
  - Phone number
- Tap photo to open call confirmation modal
- Tap card to view contact details
- Pull-to-refresh to reload contacts
- Floating action button (+) to create new contact

### Create Contact Screen
- Modal presentation
- Photo picker with options:
  - Take photo with camera
  - Choose from gallery
  - Requests permissions automatically
- Form fields:
  - Name (required)
  - Phone number (required, validated)
- Real-time form validation
- Images stored as base64

### Contact Detail Screen
- Large photo display (192x192)
- Contact name and phone number
- Action buttons:
  - Call: Opens phone dialer with confirmation
  - Delete: Removes contact with confirmation

### Phone Calling
- Uses React Native Linking API
- Confirmation modal before placing call
- Handles unsupported devices gracefully
- Works on both iOS and Android

## Testing

### Test Backend API

```bash
# Get all contacts
curl http://localhost:8001/api/contacts

# Get single contact
curl http://localhost:8001/api/contacts/{id}

# Create contact
curl -X POST http://localhost:8001/api/contacts \
  -H "Content-Type: application/json" \
  -d '{"name":"Test User","phone":"+1-555-1234","photoBase64":""}'

# Delete contact
curl -X DELETE http://localhost:8001/api/contacts/{id}
```

### Test Frontend
1. Open Expo Go app
2. Scan QR code from terminal
3. Test features:
   - View contact list
   - Tap photo to see call modal
   - Create new contact with photo
   - View contact details
   - Delete contact

## Mobile Permissions

The app requests the following permissions:
- **Camera**: To take photos for contacts
- **Photo Library**: To choose existing photos

Permissions are requested only when needed (just-in-time).

## Environment Variables

### Backend (.env)
- `MONGO_URL`: MongoDB connection string
- `DB_NAME`: Database name

### Frontend (.env)
- `EXPO_PUBLIC_BACKEND_URL`: Backend API URL
- `EXPO_PACKAGER_PROXY_URL`: Expo packager proxy URL (auto-configured)
- `EXPO_PACKAGER_HOSTNAME`: Expo packager hostname (auto-configured)

## License

MIT
