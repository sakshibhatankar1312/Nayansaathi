# PDF Generation & Answer Storage Integration Guide

## ✅ Features Added to exam.html

### 1. **Answer Storage System**
- Tracks all MCQ answers with timestamps
- Captures question text, selected answer, correct answer, and accuracy
- Stores attempt time for each question
- Records in `responses` object for later PDF generation

### 2. **Database Integration (Heartbeat)**
When a student selects an answer:
```javascript
// API Call to Flask Backend
POST /api/save-answer
{
  exam_session_id: "session-123",
  question_index: 0,
  selected_answer: "A",
  correct_answer: "A",
  time_taken_seconds: 45
}
```

### 3. **PDF Report Generation**
Click "📄 Download PDF" button after exam completion to generate a professional report with:
- Student name and roll number
- Exam date and time
- Summary statistics:
  - Total questions attempted
  - Correct answers
  - Accuracy percentage
- Question-wise details showing:
  - Question number and correctness
  - Student's selected answer
  - Correct answer
  - Time answered
- Generated timestamp

### 4. **Exam Session Creation**
On page load, automatically:
```javascript
POST /api/create-exam-session
{
  student_name: "John Doe",
  exam_type: "theory",
  language: "mr",
  total_questions: 4
}
```
Returns `exam_session_id` for all subsequent API calls

### 5. **Exam Result Synchronization**
When exam ends:
```javascript
POST /api/sync-all-state
{
  exam_session_id: "session-123",
  current_question_index: 3,
  all_answers: { /* complete answer object */ }
}
```

---

## 📋 How It Works

### On Page Load:
1. ✅ Prompts for student name and roll number
2. ✅ Creates exam session on backend
3. ✅ Initializes response tracking
4. ✅ Starts 60-minute timer

### When Selecting an Answer:
1. ✅ Updates local `answers` object
2. ✅ Tracks in `responses.answers[]` with full details
3. ✅ Calls `/api/save-answer` to save to database
4. ✅ Updates UI with visual feedback

### When Exam Ends (ESC or Timeout):
1. ✅ Calculates accuracy statistics
2. ✅ Calls `/api/sync-all-state` to finalize database
3. ✅ Displays result modal with score breakdown
4. ✅ Shows "📄 Download PDF" button

### When Clicking "Download PDF":
1. ✅ Uses jsPDF library to create PDF
2. ✅ Includes all exam details and Q&A breakdown
3. ✅ Auto-downloads file with timestamp

---

## 📊 Data Structure

### responses Object:
```javascript
{
  studentName: "John Doe",
  roll: "12345671",
  startTime: Date,
  endTime: Date,
  answers: {
    0: {
      questionId: 1,
      questionText: "MS-Word copy shortcut?",
      selected: 0,
      selectedText: "Ctrl + C",
      correct: 0,
      correctText: "Ctrl + C",
      isCorrect: true,
      timestamp: "10:45:30 AM",
      attemptedAt: "2025-04-10T10:45:30.123Z"
    }
  },
  totalAttempted: 4,
  totalCorrect: 3,
  accuracy: "75.00"
}
```

---

## 🔗 API Endpoints Required

Your Flask backend (app.py) must provide:

### 1. POST /api/create-exam-session
**Request:**
```json
{
  "student_name": "string",
  "exam_type": "theory|practical",
  "language": "mr|en",
  "total_questions": 15
}
```
**Response:**
```json
{
  "exam_session_id": "uuid",
  "student_id": 123,
  "message": "Exam session created"
}
```

### 2. POST /api/save-answer
**Request:**
```json
{
  "exam_session_id": "uuid",
  "question_index": 0,
  "selected_answer": "A",
  "correct_answer": "A",
  "time_taken_seconds": 45
}
```
**Response:**
```json
{
  "status": "success",
  "question_index": 0,
  "saved_at": "2025-04-10T10:45:30Z"
}
```

### 3. POST /api/sync-all-state
**Request:**
```json
{
  "exam_session_id": "uuid",
  "current_question_index": 3,
  "all_answers": { /* complete answers object */ }
}
```
**Response:**
```json
{
  "synced_at": "2025-04-10T10:47:00Z",
  "questions_saved": 4,
  "status": "success"
}
```

---

## 🧪 Testing the Integration

### Test Case 1: Answer Tracking
1. Open exam page
2. Select answer to Q1
3. Check browser console (F12)
4. Should see: `[PERSISTENCE] ✓ Answer saved to DB: {...}`

### Test Case 2: PDF Generation
1. Complete exam (answer a few questions)
2. Click END EXAMINATION
3. Click "📄 Download PDF" button
4. File should download: `Exam_Report_StudentName_timestamp.pdf`

### Test Case 3: Database Persistence
1. Answer 2-3 questions
2. Close browser completely
3. Open exam again with same session ID
4. Answers should be restored from database
5. Continue answering remaining questions

### Test Case 4: Accuracy Calculation
1. Answer 4 questions correctly out of 4
2. Accuracy should show as 100%
3. PDF should reflect correct breakdown

---

## 📁 Files Modified

- ✅ `templates/exam.html` - Added PDF generation and answer tracking
- ✅ `app.py` - Already has API endpoints (from previous setup)
- ✅ `models.py` - Already has database models

---

## 🚀 Usage

### Start Exam:
```
http://localhost:5000/exam?name=John%20Doe&roll=12345671
```

Or prompts for name/roll on page load.

### View Database:
```bash
sqlite3 nayan_saathi.db
SELECT * FROM exam_answer;
SELECT * FROM exam_session;
SELECT * FROM exam_result;
```

---

## ⚙️ Configuration

### PDF Library (Already Included)
```html
<script src="https://cdnjs.cloudflare.com/ajax/libs/jspdf/2.5.1/jspdf.umd.min.js"></script>
```

### Exam Duration
Edit in `exam.html`:
```javascript
let timerSecs = 3600;  // 60 minutes in seconds
```

### Question Bank
Located in `<script>` section:
```javascript
const QUESTIONS = [
  { id: 1, type: 'mcq', level: 1, mr: "...", en: "...", options: [...], correct: 0 },
  ...
]
```

---

## 🛠️ Troubleshooting

### "PDF download not working"
- Check browser console for errors (F12)
- Ensure jsPDF library loaded: `window.jspdf` should exist
- Try in a different browser

### "API calls failing"
- Verify Flask server is running: `python app.py`
- Check browser console for CORS errors
- Ensure `/api/create-exam-session` endpoint exists
- Check network tab (F12) for failed requests

### "Answers not saving"
- Verify exam session ID was created
- Check Flask logs for API errors
- Ensure database tables exist: `python -c "from app import db; db.create_all()"`

---

## 📈 Next Steps

1. ✅ Test PDF generation with sample answers
2. ✅ Verify database persistence works
3. ✅ Add admin dashboard to view exam results
4. ✅ Implement email sending of PDF reports
5. ✅ Add analytics/statistics page
6. ✅ Deploy to school server with HTTPS

---

**Version:** 1.0 | **Date:** April 10, 2025 | **Status:** Ready for Testing
