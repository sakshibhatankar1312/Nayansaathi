# Quick Implementation Guide - Add to exam.html

## Step 1: Install New Database Package

```bash
pip install Flask-SQLAlchemy==3.0.5 SQLAlchemy==2.0.20
```

Or update existing dependencies:
```bash
pip install -r requirements.txt
```

## Step 2: Initialize Database (Run Once)

```python
# In Python console or terminal
from app import app, db

with app.app_context():
    db.create_all()
    print("✓ Database tables created successfully")
```

## Step 3: Add to exam.html JavaScript

Add this code block right after the INIT section (before window.onload):

```javascript
// ══════════════════════════════════════════════════════════════════════════
// EXAM STATE PERSISTENCE - Heartbeat System
// ══════════════════════════════════════════════════════════════════════════

let examSessionId = null;
let questionStartTime = Date.now();
let syncInterval = null;

// Create exam session on page load
async function initializeExam() {
  try {
    console.log('[PERSISTENCE] Initializing exam session...');
    const response = await fetch('/api/create-exam-session', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        student_name: document.getElementById('candidateName').textContent || 'Student',
        exam_type: 'theory',
        language: 'english',
        total_questions: QUESTIONS.length
      })
    });
    
    const data = await response.json();
    if (data.status === 'success') {
      examSessionId = data.exam_session_id;
      console.log('[PERSISTENCE] ✓ Exam session created:', examSessionId);
    }
  } catch (error) {
    console.warn('[PERSISTENCE] Session creation failed (exam will continue offline):', error.message);
  }
}

// Save single answer to database (Heartbeat - fires on every answer)
async function saveAnswerToDatabase(qIdx, selectedAnswer, correctAnswer) {
  if (!examSessionId) return; // No session, skip
  
  try {
    const timeTaken = Math.floor((Date.now() - questionStartTime) / 1000);
    const response = await fetch('/api/save-answer', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        exam_session_id: examSessionId,
        question_index: qIdx,
        selected_answer: selectedAnswer,
        correct_answer: correctAnswer,
        time_taken_seconds: timeTaken
      })
    });
    
    const data = await response.json();
    if (data.status === 'success') {
      console.log('[PERSISTENCE] ✓ Answer saved to DB:', qIdx);
    }
  } catch (error) {
    console.warn('[PERSISTENCE] Save failed (exam continues offline):', error.message);
  }
}

// Full state sync (every 30 seconds)
async function syncAllStateToDatabase() {
  if (!examSessionId) return;
  
  try {
    const response = await fetch('/api/sync-all-state', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        exam_session_id: examSessionId,
        current_question_index: currentQ,
        answers: answers,
        practical_progress: {}
      })
    });
    
    const data = await response.json();
    if (data.status === 'success') {
      console.log('[PERSISTENCE] ✓ Full sync complete:', data.synced_at);
    }
  } catch (error) {
    console.warn('[PERSISTENCE] Sync failed:', error.message);
  }
}

// Start periodic sync (every 30 seconds)
function startStateSync() {
  syncInterval = setInterval(() => {
    syncAllStateToDatabase();
  }, 30000);
  console.log('[PERSISTENCE] Sync heartbeat started (every 30 seconds)');
}

// Check for previous exam and allow resume
async function checkAndResumeExam() {
  const urlParams = new URLSearchParams(window.location.search);
  const sessionId = urlParams.get('session_id');
  
  if (!sessionId) {
    console.log('[PERSISTENCE] New exam - no previous session');
    return false;
  }
  
  try {
    console.log('[PERSISTENCE] Checking for previous exam:', sessionId);
    const response = await fetch(`/api/resume-exam?exam_session_id=${sessionId}`);
    const data = await response.json();
    
    if (data.status === 'success' && data.can_resume) {
      // Restore state
      examSessionId = sessionId;
      currentQ = data.exam_session.current_question_index || 0;
      
      // Restore answers
      Object.entries(data.answers).forEach(([qIdx, ansData]) => {
        // Map answer back to option index
        const qIdx_int = parseInt(qIdx);
        const optIndex = QUESTIONS[qIdx_int].options.indexOf(ansData.selected_answer);
        if (optIndex !== -1) {
          answers[qIdx_int] = optIndex;
        }
      });
      
      console.log('[PERSISTENCE] ✓ Exam recovered:', examSessionId);
      speakEn(`Welcome back! Your exam was interrupted. Resuming from Question ${currentQ + 1}. Your ${Object.keys(answers).length} previous answers have been restored.`, () => {
        render();
      });
      return true;
    }
  } catch (error) {
    console.warn('[PERSISTENCE] Resume check failed:', error.message);
  }
  
  return false;
}

// Get current exam statistics
async function getExamStats() {
  if (!examSessionId) return;
  
  try {
    const response = await fetch(`/api/exam-stats?exam_session_id=${examSessionId}`);
    const data = await response.json();
    if (data.status === 'success') {
      console.log('[PERSISTENCE] Exam Stats:', {
        attempted: data.questions_attempted,
        correct: data.correct_answers,
        total: data.total_questions,
        current: data.current_question
      });
      return data;
    }
  } catch (error) {
    console.warn('[PERSISTENCE] Stats fetch failed:', error.message);
  }
}

// ══════════════════════════════════════════════════════════════════════════
```

## Step 4: Update selectAnswer() Function

Find the `selectAnswer()` function and modify it:

**BEFORE:**
```javascript
function selectAnswer(qIdx, optIdx) {
  answers[qIdx] = optIdx;
  updateScoreDisplay();
  render();
  const q = QUESTIONS[qIdx];
  const labels = ['A', 'B', 'C', 'D'];
  speakEn(`Option ${labels[optIdx]} selected: ${q.options[optIdx]}`);
}
```

**AFTER:**
```javascript
function selectAnswer(qIdx, optIdx) {
  answers[qIdx] = optIdx;
  updateScoreDisplay();
  render();
  const q = QUESTIONS[qIdx];
  const labels = ['A', 'B', 'C', 'D'];
  
  // PERSISTENCE: Save answer to database
  const selectedChar = labels[optIdx];
  saveAnswerToDatabase(qIdx, selectedChar, q.correct);
  
  speakEn(`Option ${selectedChar} selected: ${q.options[optIdx]}`);
}
```

## Step 5: Update window.onload()

Find the `window.onload()` function and modify it:

**BEFORE:**
```javascript
window.onload = () => {
  render();
  startTimer();
  setTimeout(() => {
    speakEn('Welcome to Nayan Saathi. Exam has started...');
  }, 800);
};
```

**AFTER:**
```javascript
window.onload = async () => {
  // Check for previous incomplete exam
  const resumed = await checkAndResumeExam();
  
  if (!resumed) {
    // New exam - initialize
    await initializeExam();
    render();
  }
  
  // Start automatic sync every 30 seconds
  startStateSync();
  
  startTimer();
  
  setTimeout(() => {
    if (resumed) {
      speakEn('Welcome back to Nayan Saathi. Exam resumed.');
    } else {
      speakEn('Welcome to Nayan Saathi. Exam has started. You have 60 minutes. Press R to hear the current question.');
    }
  }, 800);
};
```

## Step 6: Update endExam()

Find the `endExam()` function and add at the very beginning:

```javascript
async function endExam() {
  clearInterval(timerInt);
  clearInterval(syncInterval);  // Stop syncing
  synth.cancel();
  
  // Final sync before ending
  await syncAllStateToDatabase();
  
  // ... rest of your endExam() code
}
```

## Step 7: Add Cleanup on Page Unload

Add this at the end of your script:

```javascript
// Clean up on page close
window.addEventListener('beforeunload', () => {
  clearInterval(syncInterval);
  console.log('[PERSISTENCE] Exam state saved. Sync stopped.');
});
```

## Step 8: Test the Implementation

### Test 1: Start an Exam
```
1. Open http://localhost:5000/exam
2. Check browser console (F12)
3. Should see:
   [PERSISTENCE] Initializing exam session...
   [PERSISTENCE] ✓ Exam session created: <ID>
   [PERSISTENCE] Sync heartbeat started (every 30 seconds)
```

### Test 2: Answer a Question
```
1. Select answer (press 1, 2, 3, or 4)
2. Check console
3. Should see:
   [PERSISTENCE] ✓ Answer saved to DB: 0
```

### Test 3: Check Database
```
python
>>> from app import db, ExamAnswer
>>> answers = ExamAnswer.query.all()
>>> for ans in answers:
...     print(f"Q{ans.question_index}: {ans.selected_answer}")
```

### Test 4: Resume Exam After Crash
```
1. Remember your session ID from console
2. Close browser completely
3. Open: http://localhost:5000/exam?session_id=<ID>
4. Should see: "Welcome back! Your exam was interrupted..."
5. All previous answers should be restored
```

## Database File Location

The SQLite database is created at:
```
c:\Users\anush\NayanSaathiProject\nayan_saathi.db
```

View database contents:
```bash
# Install sqlite3 if needed
pip install sqlite3

# View tables
sqlite3 nayan_saathi.db ".tables"

# View all exam sessions
sqlite3 nayan_saathi.db "SELECT * FROM exam_sessions;"

# View all answers
sqlite3 nayan_saathi.db "SELECT * FROM exam_answers;"
```

## Troubleshooting

| Issue | Solution |
|-------|----------|
| "No module named models" | Make sure `models.py` is in app directory |
| Database not created | Run `python -c "from app import db, app; db.create_all()"` |
| Answers not saving | Check Flask console for errors, verify API endpoints |
| Can't resume exam | Make sure you use `?session_id=<ID>` in URL |
| Sync failing silently | Check browser console (F12) for error messages |

## Features Unlocked

✅ **Automatic Answer Saving** - Every answer saved to database immediately  
✅ **Periodic Sync** - Full state sync every 30 seconds  
✅ **Exam Recovery** - Resume from exact point after browser crash  
✅ **Offline Support** - Answers saved in memory, synced when online  
✅ **Admin Visibility** - All exam data available for analysis  
✅ **Academic Integrity** - Complete audit trail of student actions  

## Next Steps

1. **Restart Flask server**:
   ```bash
   cd c:\Users\anush\NayanSaathiProject
   pip install -r requirements.txt
   python app.py
   ```

2. **Add the JavaScript code to exam.html** following Steps 3-7 above

3. **Test the heartbeat** with Test Cases 1-4

4. **Deploy to school server** with database backups

---

**Need help?** Check `EXAM_PERSISTENCE_GUIDE.md` for full documentation.
