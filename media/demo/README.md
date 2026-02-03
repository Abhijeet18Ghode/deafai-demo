# Demo Video Directory

This directory should contain the demo video files for the registration page.

## Required Files

1. **sign-language-demo.mp4** - Main demo video in MP4 format
2. **sign-language-demo.webm** - Alternative format for better browser compatibility

## Video Specifications

### Recommended Settings:
- **Resolution**: 1280x720 (720p HD) or 1920x1080 (1080p HD)
- **Aspect Ratio**: 16:9
- **Duration**: 30-60 seconds (optimal for user attention)
- **File Size**: Under 10MB for faster loading
- **Frame Rate**: 30fps

### Content Suggestions:
1. **Introduction** (5-10 seconds)
   - Show the homepage with the text input field
   - Brief title overlay: "Sign Language Generator Demo"

2. **Text Input** (10-15 seconds)
   - Type example text like "Hello World"
   - Show character counter updating
   - Highlight the submit button

3. **Processing** (5-10 seconds)
   - Show the loading state
   - Quick transition to results page

4. **Results Display** (15-20 seconds)
   - Show the converted sign language images
   - Highlight the visual representations
   - Show statistics (success rate, character count)

5. **Conclusion** (5 seconds)
   - Show the "Try Another Text" button
   - End with logo or call-to-action

## Video Creation Tools

### Free Options:
- **OBS Studio** - Screen recording
- **DaVinci Resolve** - Video editing
- **OpenShot** - Simple video editing
- **Canva** - Online video creation

### Paid Options:
- **Camtasia** - Screen recording and editing
- **Adobe Premiere Pro** - Professional editing
- **Final Cut Pro** - Mac video editing

## File Conversion

To create both MP4 and WebM formats, you can use:

```bash
# Using FFmpeg (free tool)
ffmpeg -i input-video.mov -c:v libx264 -c:a aac sign-language-demo.mp4
ffmpeg -i input-video.mov -c:v libvpx-vp9 -c:a libvorbis sign-language-demo.webm
```

## Poster Image

Create a poster image (video-poster.jpg) in the static/images/ directory:
- **Size**: 1280x720 pixels
- **Format**: JPG or PNG
- **Content**: Attractive screenshot or designed poster
- **Text**: "Demo Video" or app branding

## Implementation Notes

The video container is fully responsive and includes:
- **Fallback content** for unsupported browsers
- **Custom play button overlay** for better UX
- **Error handling** for missing video files
- **Mobile optimization** with bandwidth considerations
- **Accessibility features** with proper alt text and controls

## Testing

After adding the video files, test:
1. Video loads and plays correctly
2. Controls work on all devices
3. Fallback content displays if video fails
4. Mobile performance is acceptable
5. File sizes are optimized for web delivery

## Security Note

Ensure video files don't contain sensitive information and are appropriate for public viewing.