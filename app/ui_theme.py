from __future__ import annotations

# PEARL keeps the 1.1.0 visual contract. The module remains the single
# stylesheet source so internal refactors do not reintroduce duplicated QSS.
def application_stylesheet() -> str:
    return r"""
            QMainWindow, QWidget { background: #101713; color: #e7eee9; }
            QScrollArea, QScrollArea > QWidget > QWidget { background: #101713; }
            QGroupBox { background: #142019; border: 1px solid #2d5a43; border-radius: 7px; margin-top: 12px; padding: 12px 10px 10px 10px; font-weight: 600; }
            QGroupBox::title { subcontrol-origin: margin; left: 10px; padding: 0 5px; color: #d8b65a; }
            QLabel#appTitle { font-size: 18px; font-weight: 800; color: #e4bc55; }
            QLabel#appSubtitle { font-size: 11px; color: #82948a; }
            QLabel#mapRouteContext { background: #17251e; border: 1px solid #315a45; border-radius: 5px; color: #b8d9c6; padding: 6px 9px; }
            QLabel#performanceLabel { font-size: 9px; color: #70857a; padding: 0 4px; }
            QLabel#versionLabel { font-size: 9px; color: #66776d; padding: 0 2px; }
            QGroupBox#monitorStatusGroup { background: #18271f; border: 2px solid #547c63; }
            QPushButton#monitorToggle { background: #9d691a; border-color: #d09632; color: white; font-weight: 800; }
            QPushButton#monitorToggle[monitoring="true"] { background: #1f633f; border-color: #5cba7d; color: #d9ffe6; }
            QLabel#statusStopped { background: #48282f; color: #ffc0c9; padding: 8px; border-radius: 6px; font-weight: 700; }
            QLabel#statusRunning { background: #1f5039; color: #b5f5cd; padding: 8px; border-radius: 6px; font-weight: 700; }
            QLabel#investmentCard { background: #28191c; border: 1px solid #8f4650; border-radius: 7px; color: #ef7777; font-weight: 700; }
            QLabel#lootCard { background: #15271c; border: 1px solid #3f8a5c; border-radius: 7px; color: #78d99b; font-weight: 700; }
            QLabel#profitCard { background: #15212d; border: 1px solid #477da8; border-radius: 7px; color: #78b9eb; font-weight: 700; }
            QLabel#profitCard[jackpot="true"] { background: #3b2b0f; border: 2px solid #d3a52f; color: #ffd76a; }
            QLabel#profitCard[jackpot="true"][pulse="true"] { background: #695018; border: 3px solid #ffe08a; color: #fff1ad; }
            QLabel#toastBalloon { background: #25372d; border: 1px solid #6e9d7d; border-radius: 8px; color: #e9f5ed; font-weight: 600; }
            QPushButton { background: #22342a; border: 1px solid #3e684f; border-radius: 5px; padding: 7px 12px; }
            QPushButton:hover { background: #2d4939; border-color: #5c8b6d; }
            QPushButton:disabled { color: #718078; background: #19221d; border-color: #29372f; }
            QPushButton#primaryButton { background: #9d691a; border-color: #d09632; color: white; font-weight: 700; }
            QPushButton#primaryButton:hover { background: #b67a1f; }
            QPushButton#primaryButton[attention="true"] { background: #d58b19; border: 3px solid #ffe08a; color: #151006; }
            QPushButton[escalationState="ready"] { background: #76551b; border-color: #c28a2c; color: #fff4d1; font-weight: 700; }
            QPushButton[escalationState="ready"][outsideMonitoring="true"] { background: #39413d; border-color: #6d7a73; color: #e2e8e4; font-weight: 700; }
            QPushButton[escalationState="unavailable"] { background: #562c31; border-color: #b75f6a; color: #ffd2d7; font-weight: 700; }
            QPushButton[escalationState="outdated"] { background: #29312d; border-color: #526058; color: #9eaaa3; font-weight: 700; }
            QPushButton[escalationState="in_progress"] { background: #805b19; border-color: #d6a23e; color: #ffe8a5; font-weight: 700; }
            QPushButton[escalationState="completed"] { background: #1f633f; border-color: #5cba7d; color: #c8f7d8; font-weight: 700; }
            QPushButton[escalationState="failed"] { background: #612d35; border-color: #b85a68; color: #ffd1d7; font-weight: 700; }
            QPushButton#secondaryButton { padding: 6px 10px; }
            QPushButton#mapUpdateButton { background: #28523c; border-color: #5a9871; font-weight: 700; }
            QPushButton#mapUpdateButton[attention="true"] { background: #7a5c19; border: 2px solid #e0b74f; color: #fff5ce; }
            QPushButton#dangerButton { background: #49262d; border-color: #8f4650; color: #ffd1d7; }
            QLineEdit, QTextEdit, QComboBox, QListWidget, QTreeWidget, QTableWidget, QListView, QTreeView, QTableView { background: #0b120e; border: 1px solid #31513f; border-radius: 4px; padding: 5px; color: #e7eee9; selection-background-color: #76551b; selection-color: #fff4d1; }
            /* Windows 10/windowsvista can otherwise source AlternateBase and
               HighlightedText from the native light palette even while PEARL
               paints a dark base.  Define every item-view role explicitly so
               alternating/selected rows stay readable on Win10/Win11 and
               under different system themes. */
            QAbstractItemView {
                background: #0b120e;
                color: #e7eee9;
                alternate-background-color: #111b16;
                selection-background-color: #76551b;
                selection-color: #fff4d1;
            }
            QListWidget::item, QListView::item, QTreeWidget::item, QTreeView::item, QTableWidget::item, QTableView::item { color: #e7eee9; }
            QListWidget::item:selected, QListView::item:selected, QTreeWidget::item:selected, QTreeView::item:selected, QTableWidget::item:selected, QTableView::item:selected { background: #76551b; color: #fff4d1; }
            QListWidget::item:disabled, QListView::item:disabled, QTreeWidget::item:disabled, QTreeView::item:disabled, QTableWidget::item:disabled, QTableView::item:disabled { color: #718078; }
            QTableWidget QPushButton { font-size: 10px; padding: 5px 6px; }
            QTableWidget QToolButton { font-size: 10px; padding: 3px; min-width: 24px; max-width: 24px; }
            QSplitter::handle { background: #243d31; }
            QSplitter::handle:hover { background: #b98225; }
            QSplitter::handle:horizontal { width: 5px; margin: 0 1px; }
            QSplitter::handle:vertical { height: 5px; margin: 1px 0; }
            QTabWidget::pane { border: 1px solid #2d5a43; border-radius: 6px; }
            QTabBar::tab { background: #1a2921; min-width: 96px; padding: 7px 9px; margin-right: 1px; }
            QTabBar::tab:selected { background: #294637; color: #f0c864; }
            QTabBar#mainTabBar::tab { background: #19271f; color: #c8d5ce; border: 1px solid #2b4738; min-width: 138px; min-height: 19px; padding: 8px 13px; margin-right: 2px; font-size: 10px; font-weight: 700; }
            QTabBar#mainTabBar::tab:hover { background: #263d31; color: #ffffff; border-color: #4d745b; }
            QTabBar#mainTabBar::tab:selected { background: #31533f; color: #ffe08a; border-color: #648c70; }
            QTabBar#plannerTabBar::tab { min-width: 142px; padding: 7px 11px; font-weight: 650; }
            QTabBar#marketRulesTabBar::tab { min-width: 112px; padding: 7px 10px; font-weight: 650; }
            QHeaderView::section { background: #1d3026; padding: 4px; border: 0; border-right: 1px solid #365846; }
            QProgressBar { border: 1px solid #3c654d; border-radius: 4px; text-align: center; }
            QProgressBar::chunk { background: #a97824; }
            QScrollBar:vertical { background: #0b120e; width: 6px; margin: 0; border: 0; }
            QScrollBar::handle:vertical { background: #3b5d4a; min-height: 18px; border-radius: 3px; }
            QScrollBar::handle:vertical:hover { background: #b98225; }
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0; background: transparent; border: 0; }
            QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical { background: transparent; }
            QScrollBar:horizontal { background: #0b120e; height: 6px; margin: 0; border: 0; }
            QScrollBar::handle:horizontal { background: #3b5d4a; min-width: 18px; border-radius: 3px; }
            QScrollBar::handle:horizontal:hover { background: #b98225; }
            QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal { width: 0; background: transparent; border: 0; }
            QScrollBar::add-page:horizontal, QScrollBar::sub-page:horizontal { background: transparent; }
            QLabel#compactFeedTitle { color: #d8b65a; font-size: 11px; font-weight: 700; padding: 1px 2px; }
            QLabel#compactFeedStatus { color: #8fa197; font-size: 9px; padding: 2px 1px; }
            QGroupBox#compactFeedBox { margin-top: 0; padding: 2px; border-radius: 4px; }
            QGroupBox#mapKillfeedCompactBox { margin-top: 0; padding: 1px; border-radius: 4px; }
            QWidget#compactFeedPage { background: transparent; }
            QToolButton#compactGearButton { background: transparent; border: 1px solid #31513f; border-radius: 2px; padding: 0; font-size: 8px; min-width: 12px; max-width: 14px; min-height: 12px; max-height: 14px; }
            QToolButton#compactGearButton:hover { background: #2d4939; border-color: #b98225; }
            QToolButton#mapFollowActiveButton { border: 1px solid #3e684f; border-radius: 5px; padding: 5px 8px; }
            QToolButton#mapFollowActiveButton:checked, QToolButton#mapFollowActiveButton[following="true"] { background: #235b3c; border: 2px solid #68c78a; color: #d9ffe6; font-weight: 700; }
            QToolButton#mapFollowActiveButton[pulse="true"] { background: #367e55; border: 2px solid #a9f2bf; color: #ffffff; }
            QLabel#donateLabel { color: #74877c; font-size: 9px; }
            QPushButton#donateButton { background: transparent; border-color: #46564c; color: #9eaa9f; font-size: 9px; padding: 3px 7px; }
            QPushButton#donateButton:hover { background: #a9711f; }
            
"""
