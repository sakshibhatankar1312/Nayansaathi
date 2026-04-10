# Nayan Saathi - Accessibility Platform for Visually Impaired Students

## Professional Overview

**Nayan Saathi** is an enterprise-grade examination platform specifically designed for conducting theory and practical examinations for students with visual impairments. Developed with accessibility as the core principle, this application provides a comprehensive, inclusive testing environment with advanced features for inclusive education.

### Platform Philosophy
- **Accessibility First**: Every feature is built with accessibility standards (WCAG 2.1 AA)
- **Student-Centric**: Designed specifically for the needs of visually impaired learners
- **Professional Grade**: Production-ready code with error handling and logging
- **Multilingual**: Full support for English, Marathi, and Hindi

---

## Key Features

### 1. **Dual Exam Modes**

#### Theory Exam Mode
- Multiple choice questions with voice input support
- **Difficulty Analysis**: Automatic word count analysis
  - Short: < 15 words
  - Medium: 15-30 words
  - Long: > 30 words
- Keyboard-based navigation (Q/O/L for repeat, 1-4 for answer selection)
- Real-time progress tracking
- Answer review before submission

#### Practical Exam Mode
- Step-by-step voice-guided tasks
- Live interaction loop with error management
- Contextual help feedback
- Task progression tracking
- Confirmation on successful completion

### 2. **Audio Engine - Indian Accent Support**

#### Clear Audio Features:
- **Professional Text-to-Speech**: 
  - pyttsx3 for English (165 WPM for clarity)
  - Google Text-to-Speech (gTTS) for Indian-accented Marathi & Hindi
  
- **Voice Stratification**:
  - Instruction Voice: 155 WPM (calm, clear)
  - Feedback Voice: 165 WPM (warm, encouraging)
  
- **Audio Output**:
  - Real-time playback
  - File-based audio for archival
  - Adjustable speed and volume

### 3. **Screen Capturing Feature**

- Full-screen capture for documentation
- Captures question state, answer selection, and system state
- Base64 encoding for web transmission
- Timestamped screenshots for audit trails
- Accessibility mode documentation

### 4. **Language Support & Flexibility**

#### Supported Languages:
1. **English** - Default with system voice
2. **Marathi** - Indian-accented via gTTS
3. **Hindi** - Indian-accented via gTTS

#### Language Features:
- Dynamic language switching during exam
- Localized instructions and feedback
- Culturally appropriate encouragement messages
- Language-specific error messages

### 5. **Difficulty Analyzer**

**Word Count-Based Analysis:**
```
Short Question (< 15 words)   → "Short question"
Medium Question (15-30 words) → "Medium length question"
Long Question (> 30 words)    → "Long question. Listen carefully"
```

**Integration Points:**
- Automatic difficulty announcement
- Adjustable listening time
- Optional question repeat

### 6. **Practical Exam Features**

#### Multi-Step Task Management:
- Sequential step progression
- Step-specific voice recognition
- Error recovery with helpful hints
- Success confirmation

#### Error Management:
- Graceful error handling
- User-friendly error messages
- Automatic retry capabilities
- Help system integration

#### Example Task Flow:
```
Step 1: Open View Menu
  └─ Expected: "view" or "menu"
  └─ Feedback: "View menu recognized!"
  
Step 2: Select Line Two
  └─ Expected: "2", "two", "second"
  └─ Feedback: "Line two selected!"
  
Step 3: Apply Bold Formatting
  └─ Expected: "bold" or "b"
  └─ Feedback: "Bold formatting applied! Task completed!"
```

### 7. **Session Management**

#### Comprehensive Tracking:
- Student identification
- Exam start/end times
- Answer history with timestamps
- Help request logging
- Error logging and recovery

#### Result Archival:
- JSON-formatted result files
- Complete audit trail
- Performance metrics
- Help utilization statistics

---

## Architecture

### Backend (Flask)

#### Core Components:

1. **AudioEngine Class**
   - Manages text-to-speech synthesis
   - Supports multiple languages
   - Professional voice configuration
   - Audio file generation

2. **VoiceRecognizer Class**
   - Google Speech-to-Text integration
   - Error handling and retry logic
   - Timeout management
   - Confidence scoring

3. **DifficultyAnalyzer Class**
   - Word count analysis
   - Complexity assessment
   - Multilingual feedback

4. **ScreenCaptureEngine Class**
   - Full-screen capture via mss
   - PNG and Base64 output
   - Timestamped filenames

5. **OCRProcessor Class**
   - Tesseract OCR integration
   - Multi-language text extraction
   - Cleaned text output

6. **ExamSession Class**
   - State management
   - Answer tracking
   - Error logging
   - Result serialization

#### API Endpoints:

```
POST /start_exam              - Initialize exam session
GET  /theory_exam            - Load theory exam interface
GET  /practical_exam         - Load practical exam interface
POST /listen                 - Process voice input
POST /listen_transcription   - Get real-time transcription
POST /difficulty_analysis    - Analyze question difficulty
POST /capture_screen         - Capture system screen
POST /ocr_process            - Extract text from image
POST /end_exam               - Finalize exam and save results
POST /help                   - Provide context-aware help
GET  /get_instructions/<lang> - Retrieve localized instructions
```

### Frontend (HTML/JavaScript/CSS)

#### Theory Exam Interface
- **Responsive Design**: Works on tablets and touchscreen devices
- **WCAG 2.1 AA Compliant**: Full accessibility support
- **Keyboard-Centric**: Minimal mouse usage required
- **High Contrast**: Enhanced readability

#### Practical Exam Interface
- **Visual Feedback**: Color-coded status indicators
- **Live Progress**: Step tracker and timer
- **Accessible Controls**: Large, touch-friendly buttons
- **Help System**: Context-sensitive assistance

---

## Installation & Setup

### System Requirements

- **Python**: 3.8+
- **OS**: Windows (with optional Linux support)
- **Microphone**: For voice input
- **Speaker**: For audio feedback
- **Tesseract OCR**: For image text extraction

### Installation Steps

#### 1. Install Python Dependencies:
```bash
pip install -r requirements.txt
```

#### 2. Install Tesseract OCR (Windows):
```
Download from: https://github.com/UB-Mannheim/tesseract/wiki
Default path: C:\Program Files\Tesseract-OCR
```

#### 3. Create Required Directories:
```bash
mkdir uploads
mkdir audio_output
mkdir screenshots
mkdir exam_results
```

#### 4. Run Application:
```bash
python app.py
```

Access at: `http://localhost:5000`

---

## Usage Guide

### For Administrators

#### Accessing Exam Results:
```bash
# Results are stored in: ./exam_results/
# Format: student_name_timestamp.json
```

#### Reviewing Logs:
```bash
tail -f nayan_saathi.log
```

#### Captured Screenshots:
```bash
# Located in: ./screenshots/
# Format: PNG images with timestamp
```

### For Students

#### Starting an Exam:

1. **Enter Your Details**:
   - Full name (required for record-keeping)
   - Language preference (English/Marathi/Hindi)
   - Exam type (Theory/Practical)

2. **Exam Instructions**:
   - Listen carefully to all instructions
   - Use keyboard shortcuts for navigation
   - Request help anytime using H key

3. **Submitting Responses**:
   - Voice input for practical tasks
   - Number keys (1-4) for theory options
   - Automatic save on completion

#### Keyboard Shortcuts:

**Theory Exam:**
- `SPACEBAR`: Start/activate voice input
- `1-4`: Select answer directly
- `Q`: Repeat question
- `O`: Repeat options
- `N`: Next question
- `B`: Previous question
- `H`: Help menu

**Practical Exam:**
- `SPACEBAR`: Start listening
- `H`: Help and instructions
- `S`: Capture screen
- `Q`: Repeat question

---

## Configuration & Customization

### Audio Configuration

**In `app.py` (AudioEngine class):**
```python
engine.setProperty('rate', 155)      # Words per minute
engine.setProperty('volume', 1.0)    # Audio volume
```

### Exam Duration

**Modify in `app.py`:**
```python
EXAM_DURATION_MINUTES = 60  # Change to desired duration
```

### Question Bank

**Theory Exam Questions** (in `theory_exam.html`):
```javascript
const examState = {
    questions: [
        {
            text: "Your question here",
            options: ["Option 1", "Option 2", "Option 3", "Option 4"],
            correctAnswer: "A"  // A, B, C, or D
        },
        // ... more questions
    ]
};
```

### Language Customization

**Add New Language** (in `app.py`):
```python
LANGUAGE_OPTIONS = {
    'english': 'en',
    'marathi': 'mr',
    'hindi': 'hi',
    'new_language': 'xx'  # Add here
}

INSTRUCTIONS = {
    'new_language': {
        'welcome': "Your translated text...",
        # ... other keys
    }
}
```

---

## Error Handling & Recovery

### Voice Recognition Errors

**Handled Scenarios:**
- Microphone unavailable → Display error message
- No speech detected → "Silence detected" response
- API timeout → Automatic retry
- Unclear speech → Request repetition

### System Errors

**Logging:**
- All errors logged to `nayan_saathi.log`
- Timestamp included for audit trail
- Stack traces for debugging

### User-Friendly Messages

All errors display in student's selected language with clear instructions on recovery steps.

---

## Accessibility Standards

### WCAG 2.1 AA Compliance

✅ **Perceivable**
- Clear, high-contrast colors (#00a0b8, #2c3e50)
- Large font sizes (minimum 14px)
- Audio descriptions for all visual elements

✅ **Operable**
- Keyboard-only navigation
- No time limits on responses
- Large, touch-friendly buttons (60x60px minimum)

✅ **Understandable**
- Simple, clear language
- Consistent UI patterns
- Contextual help available

✅ **Robust**
- Semantic HTML5
- ARIA labels and descriptions
- Cross-browser compatible

---

## Performance Metrics

### Expected Performance:

| Operation | Time |
|-----------|------|
| Exam Start | < 500ms |
| Voice Processing | 2-5 seconds |
| Question Load | < 100ms |
| Answer Save | < 200ms |
| Screen Capture | < 1 second |
| Difficulty Analysis | < 50ms |

---

## Security Considerations

### Data Protection

- ✅ Session-based authentication
- ✅ HTTPS-ready for production
- ✅ CSRF token support
- ✅ Audit logging

### Privacy

- Exam results stored locally
- No external data transmission (except gTTS)
- Student anonymization option available
- Compliance with GDPR principles

---

## Troubleshooting

### Microphone Not Working

```bash
# Test voice recognition:
python -c "import speech_recognition as sr; sr.Recognizer().listen(sr.Microphone())"
```

### Audio Not Playing

- Check speaker volume
- Verify audio drivers installed
- Test with: `python -c "import pyttsx3; pyttsx3.init().say('test'); pyttsx3.init().runAndWait()"`

### Tesseract OCR Issues

- Verify installation: `tesseract --version`
- Check path in `app.py`: `pytesseract.pytesseract.tesseract_cmd`

### Flask Port Already in Use

```bash
# Change port in app.py:
app.run(port=5001)
```

---

## Professional Recommendations

### For Large-Scale Deployment:

1. **Load Balancing**: Use Gunicorn + Nginx
2. **Database**: Add PostgreSQL for result storage
3. **CDN**: Serve static assets via CloudFlare
4. **Monitoring**: Implement ELK stack for logging
5. **Backup**: Daily automated result backups
6. **SSL/TLS**: Enable HTTPS with Let's Encrypt
7. **Rate Limiting**: Protect against abuse

### For Enhanced Testing:

1. **Unit Tests**: Implement pytest for core functions
2. **Integration Tests**: Test exam workflows end-to-end
3. **Accessibility Audit**: Use axe or WAVE tools
4. **Performance Testing**: Load test with Locust

---

## Support & Contribution

### Reporting Issues:

Document with:
- Error message and logs
- Steps to reproduce
- Browser/OS information
- Student accessibility profile

### Contributing Code:

1. Follow PEP 8 style guide
2. Add docstrings to all functions
3. Include error handling
4. Test accessibility impact
5. Update documentation

---

## License & Attribution

**Nayan Saathi** - Developed as an Accessibility Initiative for Inclusive Education

**Third-Party Libraries**:
- Flask: Web framework
- SpeechRecognition: Speech-to-text
- pyttsx3: Text-to-speech
- gTTS: Google Text-to-Speech
- pytesseract: OCR engine
- python-docx: Document handling

---

## Contact & Support

For questions, feature requests, or accessibility concerns:
- 📧 Email: support@nyansaathi.edu
- 🐛 Bug Reports: GitHub Issues
- 📞 Phone: [Support number]
- ♿ Accessibility: accessibility@nyansaathi.edu

---

**Version**: 1.0.0  
**Last Updated**: 2024  
**Status**: Production Ready

---

## Appendix: API Response Examples

### /listen Response (Practical Exam):
```json
{
    "status": "success",
    "transcript": "view",
    "feedback": "View menu recognized!",
    "next_step": 2,
    "step_complete": false
}
```

### /difficulty_analysis Response:
```json
{
    "status": "success",
    "difficulty_level": "medium",
    "message": "Medium length question with 22 words",
    "word_count": 22
}
```

### /end_exam Response:
```json
{
    "status": "success",
    "message": "Your examination has been completed successfully.",
    "result_file": "/path/to/result.json",
    "screenshot": "/path/to/screenshot.png"
}
```

---

**Documentation Complete** - Professional Grade Accessibility Platform for Visually Impaired Education
