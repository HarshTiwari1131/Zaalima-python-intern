# S-Task - Smart Task Manager 📝

A modern, feature-rich Flask To-Do application with advanced capabilities to stand out from typical task managers.

## 🌟 Features

### ⭐ Tier 1: Visual Enhancements
- **Dark Mode Toggle** - Smooth theme switching with localStorage persistence
- **Task Categories with Color Coding** - Organize tasks by Work, Personal, Shopping, Health, Study, and Other
- **Progress Bar & Statistics** - Animated circular progress bar showing completion percentage
- **Task Priority Levels** - High (🔥), Medium (⚡), and Low (✓) priority indicators
- **Drag & Drop Reordering** - Intuitively reorder tasks with smooth animations

### 🎯 Tier 2: Functionality
- **Voice Input** - Add tasks using speech recognition (🎤 microphone button)
- **Due Dates** - Set and track deadlines for your tasks
- **Search & Filter** - Filter by status (All, Active, Completed) and categories
- **Task Descriptions** - Add detailed notes to your tasks
- **Edit Tasks** - Update task details with an elegant modal interface

### 💎 Premium Features
- **Responsive Design** - Works beautifully on desktop, tablet, and mobile
- **Smooth Animations** - Delightful micro-interactions and transitions
- **Celebration Effects** - Confetti animation on 100% task completion
- **Modern UI** - Clean, professional design with Google Fonts (Poppins)

## 🚀 Installation

### Prerequisites
- Python 3.10 or higher
- Git (optional, for cloning)
- Modern web browser (Chrome, Firefox, Edge, or Safari)

### Setup Instructions

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd Project_3
   ```
   Or download and extract the ZIP file.

2. **Create a virtual environment (recommended)**
   ```bash
   python -m venv venv
   
   # On Windows
   venv\Scripts\activate
   
   # On macOS/Linux
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Initialize the database**
   ```bash
   python app.py
   ```
   The SQLite database will be created automatically on first run.

5. **Run the application**
   ```bash
   python app.py
   ```

6. **Open your browser and navigate to**
   ```
   http://localhost:5000
   ```

### Quick Start (Alternative)
If you have Conda/Anaconda installed:
```bash
conda create -n stask python=3.10
conda activate stask
pip install -r requirements.txt
python app.py
```

## 📁 Project Structure

```
s-task/
├── app.py                  # Flask application with routes and database models
├── requirements.txt        # Python dependencies
├── todo.db                # SQLite database (auto-created)
├── static/
│   ├── css/
│   │   └── style.css      # Styles with dark mode and animations
│   └── js/
│       └── script.js      # JavaScript for interactivity
└── templates/
    └── index.html         # Main HTML template
```

## 🎨 Features Guide

### Dark Mode
Click the moon/sun icon (🌙/☀️) in the navbar to toggle between light and dark themes. Your preference is saved automatically.

### Voice Input
1. Click the microphone button (🎤) next to the task input
2. Allow microphone access if prompted
3. Speak your task
4. The text will automatically appear in the input field

**Note:** Voice input requires a modern browser with Web Speech API support (Chrome, Edge, Safari).

### Drag & Drop
- Hover over the ⋮⋮ handle on any task card
- Click and drag to reorder tasks
- Release to save the new order
- The order persists in the database

### Task Categories
Choose from 6 color-coded categories:
- 🔴 Work (Red)
- 🔵 Personal (Purple)
- 🟢 Shopping (Green)
- 🟠 Health (Orange)
- 🟣 Study (Purple)
- ⚪ Other (Gray)

### Priority Levels
- 🔥 **High** - Urgent tasks (red)
- ⚡ **Medium** - Regular tasks (orange)
- ✓ **Low** - Low priority (green)

### Progress Tracking
- Real-time circular progress bar
- Shows completed vs. total tasks
- Completion percentage display
- 🎉 Celebration when all tasks are done!

## 🛠️ Technology Stack

- **Backend:** Flask 3.0.0
- **Database:** SQLite with SQLAlchemy ORM
- **Frontend:** HTML5, CSS3, Vanilla JavaScript
- **Styling:** Custom CSS with CSS Variables for theming
- **Fonts:** Google Fonts (Poppins)
- **APIs:** Web Speech API for voice input

## 📊 Database Schema

```python
class Todo(db.Model):
    id = Integer (Primary Key)
    title = String(200) - Task title
    description = Text - Optional task description
    completed = Boolean - Completion status
    category = String(50) - Task category
    priority = String(20) - High/Medium/Low
    color = String(20) - Category color code
    order = Integer - Display order for drag & drop
    due_date = DateTime - Optional due date
    created_at = DateTime - Creation timestamp
```

## 🎯 Usage Tips

1. **Quick Add:** Use the voice button for hands-free task entry
2. **Organization:** Assign categories and priorities when creating tasks
3. **Filtering:** Use the filter buttons to focus on specific tasks
4. **Reordering:** Drag tasks to prioritize your day
5. **Dark Mode:** Enable dark mode for comfortable evening use

## 🌟 What Makes S-Task Unique?

✅ **Voice Input** - Not commonly found in student projects  
✅ **Drag & Drop** - Premium interactive experience  
✅ **Dark Mode** - Modern UI/UX standard  
✅ **Progress Visualization** - Gamification element  
✅ **Category System** - Professional organization  
✅ **Smooth Animations** - Polished feel  
✅ **Responsive Design** - Works on all devices  

## 🔮 Future Enhancements

- [ ] Pomodoro timer integration
- [ ] Analytics dashboard with charts
- [ ] Recurring tasks
- [ ] Subtasks/checklists
- [ ] Export to CSV/PDF
- [ ] Multi-user support with authentication
- [ ] Real-time collaboration
- [ ] Push notifications
- [ ] PWA (Progressive Web App) support
- [ ] AI-powered task suggestions

## 🤝 Contributing

Contributions are welcome! Here's how you can help:

1. Fork the repository
2. Create a new branch (`git checkout -b feature/AmazingFeature`)
3. Make your changes
4. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
5. Push to the branch (`git push origin feature/AmazingFeature`)
6. Open a Pull Request

## 🐛 Troubleshooting

### Voice Input Not Working
- Ensure you're using a supported browser (Chrome, Edge, Safari)
- Grant microphone permissions when prompted
- Check your microphone is working in system settings

### Database Issues
- Delete `todo.db` and restart the application to recreate the database
- Ensure you have write permissions in the project directory

### Port Already in Use
If port 5000 is already in use, modify `app.py`:
```python
if __name__ == '__main__':
    app.run(debug=True, port=5001)  # Change port number
```

## 📝 License

This project is created for educational purposes as part of an internship project.

## 👨‍💻 Developer

Created with ❤️ for Zaalima Internship - Project 3

## 📧 Contact

For questions or suggestions, please open an issue on the repository.

---

**Enjoy managing your tasks smartly with S-Task! 🚀**

### ⭐ If you find this project helpful, please give it a star!
