"""Apariencia de la ventana y los controles Qt."""

WINDOW_STYLE = """
QMainWindow, QWidget#workspace {
    background: #f5f7fa;
    color: #152639;
}
QLabel { color: #152639; }
QLabel[role="title"] { font-size: 27px; font-weight: 700; }
QLabel[role="brand"] {
    color: #f7faff;
    font-size: 23px;
    font-weight: 700;
    padding-left: 9px;
}
QLabel[role="section"] { font-size: 16px; font-weight: 650; }
QLabel[role="minor"] { color: #263c53; font-weight: 600; }
QLabel[role="metric"] { color: #124873; font-size: 22px; font-weight: 700; }
QLabel[role="muted"] { color: #425970; }
QLabel[role="status"] { color: #8c361f; }
QFrame[panel="true"] {
    background: #ffffff;
    border: 1px solid #d9e1e9;
    border-radius: 9px;
}
QWidget#sidebar { background: #152c43; }
QListWidget#navigation {
    background: transparent;
    color: #e9f0f7;
    border: 0;
    outline: none;
}
QListWidget#navigation::item { padding: 11px 9px; border-radius: 6px; }
QListWidget#navigation::item:hover { background: #1c3a57; }
QListWidget#navigation::item:selected { background: #28618c; color: #ffffff; }
QScrollArea { background: transparent; border: 0; }
QLineEdit {
    min-height: 24px;
    padding: 5px 8px;
    background: #ffffff;
    color: #152639;
    border: 1px solid #bccbda;
    border-radius: 5px;
    selection-background-color: #28618c;
    selection-color: #ffffff;
}
QComboBox, QSpinBox { min-height: 33px; padding-left: 8px; }
QComboBox QAbstractItemView {
    background: #ffffff;
    color: #152639;
    selection-background-color: #28618c;
    selection-color: #ffffff;
}
QLineEdit:focus, QPushButton:focus {
    border: 1px solid #1f5f8b;
}
QPushButton {
    min-height: 24px;
    padding: 6px 10px;
    background: #ffffff;
    color: #194668;
    border: 1px solid #b7c8d9;
    border-radius: 6px;
    font-weight: 600;
}
QPushButton:hover { background: #e9f2fb; }
QPushButton[primary="true"] {
    background: #1f5f8b;
    color: #ffffff;
    border: 1px solid #1a557e;
}
QPushButton[primary="true"]:hover { background: #1b5178; }
QPushButton[primary="true"]:focus { border: 2px solid #16374f; }
QPushButton[primary="true"]:disabled {
    background: #e1e9f1;
    color: #435a72;
    border-color: #c8d6e3;
}
QTabWidget::pane { border: 1px solid #d9e1e9; border-radius: 5px; }
QTabBar::tab { padding: 9px 14px; background: #eaf0f6; color: #2d4259; }
QTabBar::tab:selected {
    background: #ffffff;
    color: #194668;
    border-bottom: 2px solid #1f5f8b;
}
QTableView {
    background: #ffffff;
    alternate-background-color: #f0f5fa;
    color: #152639;
    gridline-color: #e3eaf1;
    border: 1px solid #d9e1e9;
    selection-background-color: #d2e6f6;
    selection-color: #142b42;
}
QHeaderView::section {
    background: #eaf0f6;
    color: #263c53;
    font-weight: 600;
    border: 0;
    border-right: 1px solid #d9e1e9;
    padding: 8px;
}
"""
