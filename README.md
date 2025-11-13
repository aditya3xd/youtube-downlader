# 🎥 Video Downloader

A modern, web-based video downloader that supports YouTube, Vimeo, and many other video platforms using yt-dlp.

## ✨ Features

- 🌐 **Modern Web Interface** - Beautiful, responsive design with smooth animations
- 🎯 **Smart URL Validation** - Validates URLs before attempting download
- 📱 **Mobile Friendly** - Works great on all devices
- ⚡ **Real-time Feedback** - Loading indicators and progress feedback
- 🔗 **Direct Download Links** - Click to download your videos instantly
- 🧹 **Auto Cleanup** - Automatically removes old files to save space
- 🎨 **Beautiful UI** - Gradient backgrounds and smooth transitions

## 🚀 Quick Start

### Prerequisites
- Python 3.7+
- pip (Python package installer)

### Installation

1. **Clone or download this project**
2. **Install Python dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the application:**
   ```bash
   python app.py
   ```

4. **Open your browser and go to:**
   ```
   http://127.0.0.1:5000
   ```

### Usage

1. **Enter a video URL** in the input field (supports YouTube, Vimeo, and many others)
2. **Click "Download Video"** and wait for the download to complete
3. **Click the download link** that appears to save the file to your computer

## 🛠️ Technical Details

### Backend (Python Flask)
- **Flask** - Web framework
- **yt-dlp** - Video downloading engine
- **Flask-CORS** - Cross-origin resource sharing

### Frontend (Vanilla JavaScript + CSS)
- **Modern CSS** - Flexbox, gradients, animations
- **Responsive Design** - Works on mobile and desktop
- **Error Handling** - Comprehensive error messages and validation

### File Structure
```
project/
├── app.py              # Flask backend server
├── app.js              # Frontend JavaScript
├── index.html          # Main web page
├── requirements.txt    # Python dependencies
├── package.json        # Node.js project info
├── downloads/          # Downloaded video files (auto-created)
└── README.md           # This file
```

## 🔧 API Endpoints

- `POST /download` - Download a video from URL
- `GET /downloads/<filename>` - Download a specific file
- `POST /cleanup` - Clean up old files (optional)

## 🎨 Customization

### Styling
The CSS is embedded in `index.html` and can be easily customized:
- Change colors by modifying the gradient values
- Adjust spacing and sizing
- Add new animations or effects

### Download Options
Modify the `ydl_opts` dictionary in `app.py` to change download behavior:
- Video quality preferences
- Audio/video format selection
- Download location settings

## 🚨 Troubleshooting

### Common Issues

1. **"Module not found" errors:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Port already in use:**
   - Change the port in `app.py` (line 77)
   - Or kill the process using port 5000

3. **Download fails:**
   - Check your internet connection
   - Verify the URL is valid
   - Some videos may be region-restricted

4. **Files not downloading:**
   - Ensure the `downloads/` folder exists and is writable
   - Check disk space

### Supported Platforms
- YouTube
- Vimeo
- Twitter/X
- TikTok
- Instagram
- And many more (see yt-dlp documentation)

## 📝 License

This project is open source and available under the MIT License.

## 🤝 Contributing

Feel free to submit issues, feature requests, or pull requests to improve this project!

---

**Enjoy downloading your favorite videos! 🎉**

