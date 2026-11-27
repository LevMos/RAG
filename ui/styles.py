from __future__ import annotations


APP_STYLESHEET = """
QMainWindow {
    background: #f5f3ff;
}

#appRoot {
    background: #f5f3ff;
}

#sidebar {
    background: #eef2ff;
    border-right: 1px solid #c7d2fe;
}

#workspace {
    background: #f5f3ff;
}

#brandTitle {
    color: #312e81;
    font-size: 23px;
    font-weight: 700;
}

#brandSubtitle {
    color: #64748b;
    font-size: 12px;
}

#sidebarSectionTitle {
    color: #3730a3;
    font-size: 13px;
    font-weight: 700;
}

#sidebarMutedText {
    color: #64748b;
    font-size: 12px;
}

#pageTitle {
    color: #1e1b4b;
    font-size: 24px;
    font-weight: 700;
}

#pageSubtitle, #mutedText {
    color: #64748b;
    font-size: 12px;
}

#sectionTitle {
    color: #312e81;
    font-size: 14px;
    font-weight: 700;
}

#composer, #contentPanel {
    background: #ffffff;
    border: 1px solid #ddd6fe;
    border-radius: 10px;
}

QPushButton {
    min-height: 34px;
    padding: 7px 13px;
    border-radius: 7px;
    border: 1px solid #c4b5fd;
    background: #ffffff;
    color: #312e81;
    font-weight: 600;
}

QPushButton:hover {
    background: #f5f3ff;
    border-color: #8b5cf6;
}

QPushButton:disabled {
    color: #94a3b8;
    background: #e2e8f0;
    border-color: #cbd5e1;
}

#primaryButton, #askButton {
    background: #4f46e5;
    color: #ffffff;
    border-color: #4f46e5;
}

#primaryButton:hover, #askButton:hover {
    background: #4338ca;
    border-color: #4338ca;
}

#documentsList {
    background: #ffffff;
    color: #1e1b4b;
    border: 1px solid #c7d2fe;
    border-radius: 8px;
    padding: 8px;
    outline: 0;
}

#documentsList::item {
    padding: 10px;
    border-radius: 6px;
}

#documentsList::item:selected {
    background: #e0e7ff;
    color: #312e81;
}

#questionInput {
    background: transparent;
    color: #1e1b4b;
    border: 0;
    padding: 0;
    selection-background-color: #c4b5fd;
}

#answerView, #contextView {
    background: #ffffff;
    color: #1e1b4b;
    border: 0;
    padding: 4px;
    selection-background-color: #c4b5fd;
}

#answerView {
    font-size: 14px;
    line-height: 1.45;
}

#contextView {
    color: #475569;
    font-size: 12px;
}

#smallStepper {
    min-width: 58px;
    min-height: 30px;
    border-radius: 6px;
    border: 1px solid #c4b5fd;
    background: #ffffff;
    color: #312e81;
    padding: 2px 6px;
}

#statusBar {
    background: #f5f3ff;
    color: #64748b;
}

QMenuBar {
    background: #ffffff;
    color: #312e81;
    border-bottom: 1px solid #ddd6fe;
}

QMenuBar::item:selected {
    background: #eef2ff;
}

QMenu {
    background: #ffffff;
    border: 1px solid #c7d2fe;
}

QMenu::item:selected {
    background: #eef2ff;
}
"""
