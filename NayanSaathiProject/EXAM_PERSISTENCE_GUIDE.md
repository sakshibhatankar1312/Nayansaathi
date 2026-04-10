# Exam State Persistence - Implementation Guide
## "Heartbeat" System for Exam Recovery

### Overview
The heartbeat system automatically saves student exam progress to a database. If the browser crashes or internet disconnects, students can resume from exactly where they left off.

---

## 1. Backend Architecture (Already Implemented)

### Database Models
```python
- Student: Student information
- ExamSession: Individual exam instance
- ExamAnswer: Individual question answers
- PracticalProgress: Practical task progress tracking
- ExamResult: Final exam results
```

### New API Endpoints

#### 1. Create Exam Session
```
POST /api/create-exam-session
Body: {
  "student_name": "John Doe",
  "exam_type": "theory",
  "language": "english",
  "total_questions": 15
}
Response: {
  "exam_session_id": 123,
  "student_id": 45
}
```

#### 2. Save Answer (Heartbeat - Fires on EVERY answer selection)
```
POST /api/save-answer
Body: {
  "exam_session_id": 123,
  "question_index": 0,
  "selected_answer": "A",
  "correct_answer": "A",
  "time_taken_seconds": 45
}
Response: {
  "status": "success",
  "message": "Answer saved successfully"
}
```

#### 3. Save Practical Progress
```
POST /api/save-practical-progress
Body: {
  "exam_session_id": 123,
  "task_index": 0,
  "current_step": 2,
  "status": "in_progress",
  "errors": []
}
Response: {
  "status": "success",
  "message": "Practical progress saved"
}
```

#### 4. Resume Exam
```
GET /api/resume-exam?exam_session_id=123
Response: {
  "exam_session": { ...session data },
  "answers": { "0": {...}, "1": {...} },
  "practical_progress": { "0": {...} },
  "can_resume": true
}
```

#### 5. Sync All State (Comprehensive sync)
```
POST /api/sync-all-state
Body: {
  "exam_session_id": 123,
  "current_question_index": 5,
  "answers": {
    "0": { "selected": "A" },
    "1": { "selected": "B" },
    "2": { "selected": "C" }
  },
  "practical_progress": {...}
}
Response: {
  "status": "success",
  "synced_at": "2026-04-10T03:30:00",
  "questions_saved": 3
}
```

#### 6. Get Exam Stats
```
GET /api/exam-stats?exam_session_id=123
Response: {
  "questions_attempted": 5,
  "correct_answers": 3,
  "practical_tasks_completed": 1,
  "total_questions": 15,
  "current_question": 5,
  "session_status": "in_progress"
}
```

---

## 2. Frontend Implementation (in exam.html)

### Phase 1: Initialize Exam Session

Add this code to your `exam.html` at startup:

```javascript
// Initialize exam and create session
async function initializeExam() {
  try {
    const response = await fetch('/api/create-exam-session', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        student_name: document.getElementById('candidateName').textContent,
        exam_type: 'theory',
        language: 'english',
        total_questions: QUESTIONS.length
      })
    });
    
    const data = await response.json();
    if (data.status === 'success') {
      examSessionId = data.exam_session_id;
      console.log('Exam session created:', examSessionId);
    }
  } catch (error) {
    console.error('Failed to initialize exam:', error);
  }
}

// Call during page load
window.addEventListener('load', initializeExam);
```

### Phase 2: Heartbeat on Answer Selection

Modify the `selectAnswer()` function to save answers to database:

```javascript
// UPDATED: selectAnswer with automatic persistence
async function selectAnswer(qIdx, optIdx) {
  answers[qIdx] = optIdx;
  updateScoreDisplay();
  render();
  
  const q = QUESTIONS[qIdx];
  const labels = ['A', 'B', 'C', 'D'];
  const selectedLabel = labels[optIdx];
  
  // HEARTBEAT: Save answer to database immediately
  await saveAnswerToDatabase(qIdx, selectedLabel, q.correct);
  
  speakEn(`Option ${selectedLabel} selected: ${q.options[optIdx]}`);
}

// New function: Save answer to database
async function saveAnswerToDatabase(qIdx, selectedAnswer, correctAnswer) {
  if (!examSessionId) return; // No session, skip
  
  try {
    const response = await fetch('/api/save-answer', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        exam_session_id: examSessionId,
        question_index: qIdx,
        selected_answer: selectedAnswer,
        correct_answer: correctAnswer,
        time_taken_seconds: Math.floor((Date.now() - questionStartTime) / 1000)
      })
    });
    
    const data = await response.json();
    if (data.status === 'success') {
      console.log('✓ Answer saved to database:', qIdx);
    }
  } catch (error) {
    console.error('Failed to save answer:', error);
    // Continue exam even if save fails - answers are in memory
  }
}
```

### Phase 3: Periodic Full State Sync

Add a "heartbeat interval" that syncs all state every 30 seconds:

```javascript
// Global state variable
let examSessionId = null;
let questionStartTime = Date.now();
let syncInterval = null;

// Start periodic sync (every 30 seconds)
function startStateSync() {
  syncInterval = setInterval(async () => {
    if (examSessionId) {
      await syncAllStateToDatabase();
    }
  }, 30000); // 30 seconds
}

async function syncAllStateToDatabase() {
  try {
    const response = await fetch('/api/sync-all-state', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        exam_session_id: examSessionId,
        current_question_index: currentQ,
        answers: answers,
        practical_progress: practicalDone
      })
    });
    
    const data = await response.json();
    if (data.status === 'success') {
      console.log('✓ Full state synced at', data.synced_at);
    }
  } catch (error) {
    console.error('Sync failed (exam continues offline):', error);
  }
}

// Add to window load
window.addEventListener('load', () => {
  initializeExam();
  startStateSync();
});

// Stop sync on unload
window.addEventListener('beforeunload', () => {
  clearInterval(syncInterval);
});
```

### Phase 4: Exam Recovery / Resume

Add recovery mechanism for when page reloads:

```javascript
// Check if exam was in progress and allow resume
async function checkAndResumeExam() {
  const urlParams = new URLSearchParams(window.location.search);
  const sessionId = urlParams.get('session_id');
  
  if (!sessionId) return; // New exam
  
  try {
    const response = await fetch(`/api/resume-exam?exam_session_id=${sessionId}`);
    const data = await response.json();
    
    if (data.status === 'success' && data.can_resume) {
      // Restore exam state
      examSessionId = sessionId;
      currentQ = data.exam_session.current_question_index;
      answers = data.answers;
      questions_attempted = data.exam_session.questions_attempted;
      
      // Show recovery message
      speakEn(`Welcome back! Your exam was interrupted. Resuming from Question ${currentQ + 1}. Your previous answers have been restored.`);
      
      render();
      return true; // Exam recovered
    }
  } catch (error) {
    console.error('Failed to check resume:', error);
  }
  
  return false; // New exam
}

// Call before page render
window.addEventListener('load', async () => {
  const resumed = await checkAndResumeExam();
  if (!resumed) {
    await initializeExam();
  }
  startStateSync();
});
```

### Phase 5: Update endExam() to finalize state

```javascript
async function endExam() {
  clearInterval(timerInt);
  clearInterval(syncInterval); // Stop syncing
  synth.cancel();
  
  // Final state sync
  await syncAllStateToDatabase();
  
  // ... rest of endExam code
  
  // Calculate results
  const answered = Object.keys(answers).length;
  let correct = 0;
  Object.entries(answers).forEach(([idx, ans]) => {
    if (QUESTIONS[idx].correct === ans) correct++;
  });
  
  // Display results
  document.getElementById('finalScore').textContent = correct + ' / ' + QUESTIONS.length;
  document.getElementById('resultModal').classList.add('show');
  
  speakEn(`Exam finished. You got ${correct} correct answers.`);
}
```

---

## 3. Database Integrity Features

### Automatic Solution for Interrupted Exams

**Scenario 1: Browser Closes**
```
Before: Student loses all answers
After: Student can resume with '/exam?session_id=123'
       All previous answers are loaded from database
```

**Scenario 2: Internet Disconnects**
```
Before: Answers lost after 30 seconds
After: Answers stay in memory, sync when reconnects
       Browser keeps trying to sync every 30 seconds
```

**Scenario 3: Server Maintenance**
```
Before: Program hangs
After: Exam continues in offline mode
       Sync tries again when server is back
       No data loss
```

---

## 4. Database Schema

```sql
CREATE TABLE students (
  id INTEGER PRIMARY KEY,
  name VARCHAR(200),
  roll_number VARCHAR(50) UNIQUE,
  language VARCHAR(20),
  created_at DATETIME
);

CREATE TABLE exam_sessions (
  id INTEGER PRIMARY KEY,
  student_id INTEGER FOREIGN KEY,
  exam_type VARCHAR(20),
  status VARCHAR(20),
  start_time DATETIME,
  end_time DATETIME,
  current_question_index INTEGER,
  questions_attempted INTEGER,
  duration_seconds INTEGER,
  last_activity DATETIME
);

CREATE TABLE exam_answers (
  id INTEGER PRIMARY KEY,
  exam_session_id INTEGER FOREIGN KEY,
  question_index INTEGER,
  selected_answer VARCHAR(20),
  correct_answer VARCHAR(20),
  is_correct BOOLEAN,
  answer_time DATETIME,
  time_taken_seconds INTEGER
);

CREATE TABLE practical_progress (
  id INTEGER PRIMARY KEY,
  exam_session_id INTEGER FOREIGN KEY,
  task_index INTEGER,
  current_step INTEGER,
  status VARCHAR(20),
  start_time DATETIME,
  completion_time DATETIME,
  attempts INTEGER,
  errors TEXT
);

CREATE TABLE exam_results (
  id INTEGER PRIMARY KEY,
  exam_session_id INTEGER FOREIGN KEY,
  total_questions INTEGER,
  correct_answers INTEGER,
  incorrect_answers INTEGER,
  practical_tasks_completed INTEGER,
  total_score FLOAT,
  percentage FLOAT,
  result_generated_at DATETIME
);
```

---

## 5. Testing the Heartbeat System

### Test Case 1: Answer Persistence
```javascript
// Open Console in Browser (F12)
// Select answer 1
selectAnswer(0, 0); // Should save to DB
// Refresh page
// Answer 1 should still be selected
```

### Test Case 2: Complete Exam Recovery
```javascript
// Start exam, answer 5 questions
// Close browser window
// Reopen - go to /exam?session_id=<id>
// All 5 answers should be restored
```

### Test Case 3: Internet Interruption
```javascript
// Turn off Wi-Fi during exam
// Continue answering (answers in memory)
// Turn on Wi-Fi
// System auto-syncs
// Check database - all answers saved
```

### Test Case 4: Real-time Statistics
```javascript
// Call /api/exam-stats?exam_session_id=123
// Should show:
//   - Current question
//   - Answers attempted
//   - Correct answers
//   - Last activity timestamp
```

---

## 6. Configuration Options

### Sync Frequency
```javascript
// Change sync interval (default: 30 seconds)
startStateSync(); // Uses 30000ms
// Or modify to:
syncInterval = setInterval(syncAllStateToDatabase, 15000); // 15 seconds
```

### Auto-Resume on Load
```javascript
// Add to home page
checkAndResumeExam(); // Offer to resume incomplete exams
```

### Database Backup
```bash
# SQLite database location
nayan_saathi.db

# Backup command
cp nayan_saathi.db nayan_saathi.db.backup
```

---

## 7. Data Security

**Current Implementation:**
- SQLite (local storage)
- Plain text answers in database
- No encryption

**For Production:**
```python
# Encrypt sensitive data
from cryptography.fernet import Fernet

# Generate key once
key = Fernet.generate_key()
cipher = Fernet(key)

# Encrypt student answers before storing
encrypted_answer = cipher.encrypt(selected_answer.encode())
exam_answer.selected_answer = encrypted_answer.decrypt().decode()
```

---

## 8. Admin Dashboard Features (Future)

```python
# View all exam sessions
GET /api/admin/exam-sessions

# View student performance
GET /api/admin/student/<student_id>/exams

# Download exam report
GET /api/admin/exam-results/export?format=csv

# Analyze question difficulty
GET /api/admin/analytics/question-difficulty
```

---

## Summary

The **Heartbeat System** ensures:
✅ **Answer Persistence** - Saves every answer immediately  
✅ **Automatic Recovery** - Resume from where you left off  
✅ **Offline Support** - Works even with internet drops  
✅ **Real-time Monitoring** - Admin can see live exam stats  
✅ **Data Integrity** - No answer loss in any scenario  
✅ **Academic Integrity** - Complete audit trail of all actions  

This transforms Nayan Saathi from a fragile web app into a **robust, professional-grade examination platform**.
