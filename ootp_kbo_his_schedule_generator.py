import sys
import os
import itertools
from functools import partial
from PyQt5.QtWidgets import (
    QApplication, QWidget, QLabel, QPushButton, QSpinBox, QVBoxLayout, QCalendarWidget,
    QComboBox, QFileDialog, QMessageBox, QCheckBox, QGridLayout, QGroupBox, QScrollArea,
    QHBoxLayout, QSplitter, QTextBrowser, QFrame, QSizePolicy
)
from PyQt5.QtCore import QDate, Qt, QUrl, QSize
from PyQt5.QtGui import QPixmap, QFont, QPalette, QColor, QIcon

from baseball_scheduler import (
    get_allstar_dates,
    get_available_dates,
    generate_schedule,
    # stretch_schedule,  # 170일 스트레치 기능 주석처리
    export_schedule_to_ootp_xml,
    generate_series,
)


class ModernButton(QPushButton):
    """현대적인 스타일의 버튼"""
    def __init__(self, text, primary=False):
        super().__init__(text)
        self.primary = primary
        self.setMinimumHeight(40)
        self.setFont(QFont("Segoe UI", 10, QFont.Bold))
        self.setCursor(Qt.PointingHandCursor)
        self.apply_style()
    
    def apply_style(self):
        if self.primary:
            self.setStyleSheet("""
                QPushButton {
                    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                        stop:0 #3498db, stop:1 #2980b9);
                    color: white;
                    border: none;
                    border-radius: 8px;
                    padding: 10px 20px;
                    font-weight: bold;
                }
                QPushButton:hover {
                    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                        stop:0 #5dade2, stop:1 #3498db);
                }
                QPushButton:pressed {
                    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                        stop:0 #2980b9, stop:1 #21618c);
                }
            """)
        else:
            self.setStyleSheet("""
                QPushButton {
                    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                        stop:0 #34495e, stop:1 #2c3e50);
                    color: white;
                    border: 2px solid #34495e;
                    border-radius: 8px;
                    padding: 8px 16px;
                }
                QPushButton:hover {
                    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                        stop:0 #3c6382, stop:1 #34495e);
                    border-color: #3498db;
                }
            """)


class ModernSpinBox(QSpinBox):
    """현대적인 스타일의 스핀박스"""
    def __init__(self):
        super().__init__()
        self.setMinimumHeight(35)
        self.setFont(QFont("Segoe UI", 10))
        self.setStyleSheet("""
            QSpinBox {
                background-color: #34495e;
                color: #ecf0f1;
                border: 2px solid #34495e;
                border-radius: 6px;
                padding: 5px 10px;
                font-size: 11pt;
            }
            QSpinBox:focus {
                border-color: #3498db;
                background-color: #3c6382;
            }
            QSpinBox::up-button, QSpinBox::down-button {
                background-color: #2c3e50;
                border: none;
                border-radius: 3px;
                margin: 1px;
            }
            QSpinBox::up-button:hover, QSpinBox::down-button:hover {
                background-color: #3498db;
            }
        """)


class ModernComboBox(QComboBox):
    """현대적인 스타일의 콤보박스"""
    def __init__(self):
        super().__init__()
        self.setMinimumHeight(35)
        self.setFont(QFont("Segoe UI", 10))
        self.setStyleSheet("""
            QComboBox {
                background-color: #34495e;
                color: #ecf0f1;
                border: 2px solid #34495e;
                border-radius: 6px;
                padding: 5px 10px;
                font-size: 11pt;
            }
            QComboBox:focus {
                border-color: #3498db;
                background-color: #3c6382;
            }
            QComboBox::drop-down {
                border: none;
                width: 20px;
            }
            QComboBox::down-arrow {
                image: none;
                border-left: 5px solid transparent;
                border-right: 5px solid transparent;
                border-top: 5px solid #ecf0f1;
                margin-right: 5px;
            }
            QComboBox QAbstractItemView {
                background-color: #34495e;
                color: #ecf0f1;
                border: 2px solid #3498db;
                border-radius: 6px;
                selection-background-color: #3498db;
            }
        """)


class ModernCheckBox(QCheckBox):
    """현대적인 스타일의 체크박스"""
    def __init__(self, text):
        super().__init__(text)
        self.setFont(QFont("Segoe UI", 10))
        self.setStyleSheet("""
            QCheckBox {
                color: #ecf0f1;
                spacing: 8px;
                font-size: 11pt;
            }
            QCheckBox::indicator {
                width: 18px;
                height: 18px;
                border: 2px solid #34495e;
                border-radius: 4px;
                background-color: #2c3e50;
            }
            QCheckBox::indicator:checked {
                background-color: #3498db;
                border-color: #3498db;
                image: url(data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMTIiIGhlaWdodD0iMTIiIHZpZXdCb3g9IjAgMCAxMiAxMiIgZmlsbD0ibm9uZSIgeG1sbnM9Imh0dHA6Ly93d3cudzMub3JnLzIwMDAvc3ZnIj4KPHBhdGggZD0iTTEwIDNMNC41IDguNUwyIDYiIHN0cm9rZT0id2hpdGUiIHN0cm9rZS13aWR0aD0iMiIgc3Ryb2tlLWxpbmVjYXA9InJvdW5kIiBzdHJva2UtbGluZWpvaW49InJvdW5kIi8+Cjwvc3ZnPgo=);
            }
            QCheckBox::indicator:hover {
                border-color: #3498db;
            }
        """)


class CustomScrollArea(QScrollArea):
    """휠 스크롤 민감도를 조절한 커스텀 스크롤 영역"""
    def __init__(self, wheel_step=8):
        super().__init__()
        self.wheel_step = wheel_step
        
    def wheelEvent(self, event):
        """휠 이벤트 오버라이드 - 민감도 조절"""
        # 휠 델타를 조절된 스텝으로 변환
        delta = event.angleDelta().y()
        scroll_bar = self.verticalScrollBar()
        
        # 현재 위치에서 조절된 스텝만큼 이동
        new_pos = scroll_bar.value() - (delta // 120) * self.wheel_step
        scroll_bar.setValue(new_pos)
        
        # 이벤트 처리 완료
        event.accept()


class SchedulerGUI(QWidget):
    def resource_path(self, relative_path):
        if hasattr(sys, '_MEIPASS'):
            return os.path.join(sys._MEIPASS, relative_path)
        return os.path.join(os.path.abspath("."), relative_path)

    def __init__(self):
        super().__init__()
        self.structure_presets = []
        self.structure_widgets = []
        self.html_content = ""

        self.setWindowTitle("⚾ OOTP KBO 히스토리컬 모드 스케줄 생성기")
        self.setGeometry(100, 100, 1400, 900)
        self.setMinimumSize(1200, 700)
        
        # 현대적인 다크 테마 적용
        self.apply_modern_theme()
        
        # 메인 레이아웃을 스플리터로 구성
        main_splitter = QSplitter(Qt.Horizontal)
        main_splitter.setHandleWidth(3)
        main_splitter.setStyleSheet("""
            QSplitter::handle {
                background-color: #34495e;
                border-radius: 2px;
            }
            QSplitter::handle:hover {
                background-color: #3498db;
            }
        """)
        
        # 왼쪽 패널 (설정)
        left_panel = self.create_left_panel()
        
        # 오른쪽 패널 (스케줄 뷰어)
        right_panel = self.create_right_panel()

        # 스플리터에 패널 추가
        main_splitter.addWidget(left_panel)
        main_splitter.addWidget(right_panel)
        main_splitter.setSizes([500, 900])

        # 메인 레이아웃 설정
        main_layout = QHBoxLayout()
        main_layout.addWidget(main_splitter)
        main_layout.setContentsMargins(0, 0, 0, 0)
        self.setLayout(main_layout)

    def apply_modern_theme(self):
        """현대적인 다크 테마 적용"""
        self.setStyleSheet("""
            QWidget {
                background-color: #1a1a2e;
                color: #ecf0f1;
                font-family: 'Segoe UI', 'Malgun Gothic';
                font-size: 11pt;
            }
            QLabel {
                color: #ecf0f1;
                font-weight: 500;
            }
            QGroupBox {
                border: 2px solid #34495e;
                border-radius: 10px;
                margin-top: 15px;
                padding: 15px;
                font-weight: bold;
                color: #3498db;
                background-color: #16213e;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 8px 0 8px;
                background-color: #16213e;
            }
            QScrollArea {
                border: none;
                background-color: transparent;
            }
            QScrollBar:vertical {
                background-color: #2c3e50;
                width: 12px;
                border-radius: 6px;
            }
            QScrollBar::handle:vertical {
                background-color: #34495e;
                border-radius: 6px;
                min-height: 20px;
            }
            QScrollBar::handle:vertical:hover {
                background-color: #3498db;
            }
        """)

    def create_left_panel(self):
        """왼쪽 설정 패널 생성"""
        left_panel = QWidget()
        left_layout = QVBoxLayout(left_panel)
        left_layout.setContentsMargins(20, 20, 20, 20)
        left_layout.setSpacing(15)
        
        # 스크롤 영역 (휠 스크롤 민감도 조절)
        scroll = CustomScrollArea(wheel_step=8)  # 휠 스크롤 민감도 조절 (작을수록 민감)
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        
        container = QWidget()
        main_layout = QVBoxLayout(container)
        main_layout.setSpacing(20)

        # 로고 섹션
        self.create_logo_section(main_layout)
        
        # 프리셋 섹션
        self.create_preset_section(main_layout)
        
        # 리그 구조 섹션
        self.create_structure_section(main_layout)
        
        # 게임 설정 섹션
        self.create_game_settings_section(main_layout)
        
        # 캘린더 섹션
        self.create_calendar_section(main_layout)
        
        # 옵션 섹션
        self.create_options_section(main_layout)
        
        # 생성 버튼
        self.create_generate_button(main_layout)

        scroll.setWidget(container)
        left_layout.addWidget(scroll)
        
        return left_panel

    def create_logo_section(self, layout):
        """로고 섹션 생성"""
        logo_path = self.resource_path("대지 1.png")
        if os.path.exists(logo_path):
            logo_label = QLabel()
            logo_pixmap = QPixmap(logo_path)
            logo_pixmap = logo_pixmap.scaledToHeight(150, Qt.SmoothTransformation)
            logo_label.setPixmap(logo_pixmap)
            logo_label.setAlignment(Qt.AlignCenter)
            logo_label.setStyleSheet("margin: 10px;")
            layout.addWidget(logo_label)

    def create_preset_section(self, layout):
        """프리셋 섹션 생성"""
        preset_group = QGroupBox("🏆 리그 구조 프리셋")
        preset_layout = QVBoxLayout(preset_group)
        
        self.presets = {
            "1982-1985 KBO 히스토리컬 (1리그 2디비전, 각 3팀)": [3, 3],
            "1986-1990 KBO 히스토리컬 (1리그 2디비전, 3팀/4팀)": [3, 4],
            "1991-2012 KBO 히스토리컬 (1리그 2디비전, 각 4팀)": [4, 4],
            "2013-2014 KBO 히스토리컬 (1리그 2디비전, 4팀/5팀)": [4, 5],
            "2015~ KBO 히스토리컬 (1리그 2디비전, 각 5팀)": [5, 5],
        }

        self.preset_combo = ModernComboBox()
        self.preset_combo.addItem("📝 직접 설정")
        for name in self.presets.keys():
            self.preset_combo.addItem(name)
        self.preset_combo.currentIndexChanged.connect(self.apply_preset)
        
        preset_layout.addWidget(self.preset_combo)
        layout.addWidget(preset_group)

    def create_structure_section(self, layout):
        """리그 구조 섹션 생성"""
        self.structure_group = QGroupBox("🏟️ 리그 구조 설정")
        structure_layout = QGridLayout(self.structure_group)
        structure_layout.setSpacing(15)
        
        # 디비전 1
        structure_layout.addWidget(QLabel("디비전 1 팀 수:"), 0, 0)
        self.division1_input = ModernSpinBox()
        self.division1_input.setMinimum(1)
        self.division1_input.setMaximum(10)
        self.division1_input.setValue(5)
        self.division1_input.valueChanged.connect(self.update_team_count)
        structure_layout.addWidget(self.division1_input, 0, 1)
        
        # 디비전 2
        structure_layout.addWidget(QLabel("디비전 2 팀 수:"), 1, 0)
        self.division2_input = ModernSpinBox()
        self.division2_input.setMinimum(1)
        self.division2_input.setMaximum(10)
        self.division2_input.setValue(5)
        self.division2_input.valueChanged.connect(self.update_team_count)
        structure_layout.addWidget(self.division2_input, 1, 1)
        
        # 총 팀 수 표시
        self.team_count_label = QLabel("총 팀 수: 10")
        self.team_count_label.setStyleSheet("""
            QLabel {
                color: #3498db;
                font-weight: bold;
                font-size: 12pt;
                padding: 10px;
                background-color: #2c3e50;
                border-radius: 6px;
            }
        """)
        structure_layout.addWidget(self.team_count_label, 2, 0, 1, 2)
        
        layout.addWidget(self.structure_group)

    def create_game_settings_section(self, layout):
        """게임 설정 섹션 생성"""
        game_group = QGroupBox("⚾ 게임 설정")
        game_layout = QGridLayout(game_group)
        game_layout.setSpacing(15)
        
        # 팀 간 게임 수
        game_layout.addWidget(QLabel("팀 간 총 경기 수:"), 0, 0)
        self.games_input = ModernSpinBox()
        self.games_input.setMinimum(1)
        self.games_input.setMaximum(100)
        self.games_input.setValue(16)
        game_layout.addWidget(self.games_input, 0, 1)
        
        # 올스타 주간
        game_layout.addWidget(QLabel("올스타 주간 (7월 n째 주):"), 1, 0)
        self.allstar_week_input = ModernSpinBox()
        self.allstar_week_input.setMinimum(1)
        self.allstar_week_input.setMaximum(5)
        self.allstar_week_input.setValue(2)
        game_layout.addWidget(self.allstar_week_input, 1, 1)
        
        layout.addWidget(game_group)

    def create_calendar_section(self, layout):
        """캘린더 섹션 생성"""
        calendar_group = QGroupBox("📅 개막일 선택")
        calendar_layout = QVBoxLayout(calendar_group)
        
        # 캘린더 설명 추가
        calendar_info = QLabel("🎯 개막일은 토요일만 선택 가능합니다")
        calendar_info.setStyleSheet("""
            QLabel {
                color: #3498db;
                font-size: 10pt;
                font-style: italic;
                padding: 5px;
                background-color: rgba(52, 152, 219, 0.1);
                border-radius: 6px;
                margin-bottom: 10px;
            }
        """)
        calendar_info.setAlignment(Qt.AlignCenter)
        calendar_layout.addWidget(calendar_info)
        
        self.calendar = QCalendarWidget()
        self.calendar.setGridVisible(True)
        self.calendar.clicked.connect(self.check_saturday)
        self.calendar.setStyleSheet("""
            QCalendarWidget {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #2c3e50, stop:1 #34495e);
                color: #ecf0f1;
                border: 3px solid #3498db;
                border-radius: 15px;
                padding: 10px;
                font-family: 'Segoe UI', 'Malgun Gothic';
            }
            
            QCalendarWidget QWidget {
                alternate-background-color: #2c3e50;
                color: #ecf0f1;
                background-color: transparent;
            }
            
                         QCalendarWidget QAbstractItemView:enabled {
                 background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                     stop:0 #34495e, stop:1 #2c3e50);
                 color: #ecf0f1;
                 selection-background-color: #3498db;
                 selection-color: #ffffff;
                 gridline-color: #7f8c8d;
                 border: none;
                 border-radius: 8px;
                 padding: 2px;
             }
            
            QCalendarWidget QAbstractItemView:enabled:hover {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #3c6382, stop:1 #34495e);
            }
            
            QCalendarWidget QToolButton {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #3498db, stop:1 #2980b9);
                color: #ffffff;
                border: none;
                border-radius: 8px;
                font-weight: bold;
                font-size: 11pt;
                padding: 8px 12px;
                margin: 2px;
                min-width: 60px;
            }
            
                         QCalendarWidget QToolButton:hover {
                 background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                     stop:0 #5dade2, stop:1 #3498db);
             }
            
            QCalendarWidget QToolButton:pressed {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #2980b9, stop:1 #21618c);
            }
            
            QCalendarWidget QSpinBox {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #34495e, stop:1 #2c3e50);
                color: #ecf0f1;
                border: 2px solid #3498db;
                border-radius: 6px;
                padding: 4px 8px;
                font-weight: bold;
                font-size: 11pt;
            }
            
            QCalendarWidget QSpinBox:focus {
                border-color: #5dade2;
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #3c6382, stop:1 #34495e);
            }
            
            QCalendarWidget QSpinBox::up-button, QCalendarWidget QSpinBox::down-button {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #3498db, stop:1 #2980b9);
                border: none;
                border-radius: 4px;
                margin: 1px;
                min-width: 16px;
                min-height: 16px;
            }
            
            QCalendarWidget QSpinBox::up-button:hover, QCalendarWidget QSpinBox::down-button:hover {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #5dade2, stop:1 #3498db);
            }
            
            QCalendarWidget QSpinBox::up-arrow {
                image: none;
                border-left: 4px solid transparent;
                border-right: 4px solid transparent;
                border-bottom: 6px solid white;
                margin-top: 2px;
            }
            
            QCalendarWidget QSpinBox::down-arrow {
                image: none;
                border-left: 4px solid transparent;
                border-right: 4px solid transparent;
                border-top: 6px solid white;
                margin-bottom: 2px;
            }
            
            QCalendarWidget QAbstractItemView:enabled QTableCornerButton::section {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #3498db, stop:1 #2980b9);
                color: white;
                font-weight: bold;
                border: none;
                border-radius: 4px;
            }
            
            QCalendarWidget QAbstractItemView:enabled QTableCornerButton::section:hover {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #5dade2, stop:1 #3498db);
            }
        """)
        
        # 캘린더 크기 설정
        self.calendar.setMinimumHeight(320)
        self.calendar.setMaximumHeight(380)
        
        # 캘린더 헤더 설정
        self.calendar.setHeaderTextFormat(self.calendar.headerTextFormat())
        
        # 오늘 날짜를 기본 선택
        today = QDate.currentDate()
        # 토요일로 조정
        while today.dayOfWeek() != 6:
            today = today.addDays(1)
        self.calendar.setSelectedDate(today)
        
        calendar_layout.addWidget(self.calendar)
        layout.addWidget(calendar_group)

    def create_options_section(self, layout):
        """옵션 섹션 생성"""
        # 옵션 섹션 제거 - 기본값으로 고정
        pass

    def create_generate_button(self, layout):
        """생성 버튼 생성"""
        self.save_button = ModernButton("🚀 스케줄 생성 및 저장", primary=True)
        self.save_button.clicked.connect(self.generate_and_save)
        self.save_button.setMinimumHeight(50)
        layout.addWidget(self.save_button)

    def create_right_panel(self):
        """오른쪽 스케줄 뷰어 패널 생성"""
        right_panel = QWidget()
        right_layout = QVBoxLayout(right_panel)
        right_layout.setContentsMargins(20, 20, 20, 20)
        right_layout.setSpacing(15)
        
        # 제목
        title_label = QLabel("📋 생성된 스케줄")
        title_label.setStyleSheet("""
            QLabel {
                color: #3498db;
                font-size: 16pt;
                font-weight: bold;
                padding: 10px;
                background-color: #2c3e50;
                border-radius: 8px;
            }
        """)
        title_label.setAlignment(Qt.AlignCenter)
        right_layout.addWidget(title_label)
        
        # 스케줄 뷰어
        self.text_browser = QTextBrowser()
        self.text_browser.setStyleSheet("""
            QTextBrowser {
                background-color: #2c3e50;
                color: #ecf0f1;
                border: 2px solid #34495e;
                border-radius: 8px;
                padding: 10px;
                font-family: 'Consolas', 'Monaco', monospace;
                font-size: 10pt;
            }
        """)
        self.text_browser.setHtml("""
            <html>
            <head><meta charset="UTF-8"></head>
            <body style="background-color: #2c3e50; color: #ecf0f1; font-family: Arial;">
                <div style="text-align: center; padding: 50px;">
                    <h2>🎯 스케줄을 생성해주세요</h2>
                    <p>왼쪽에서 설정을 완료하고 "스케줄 생성 및 저장" 버튼을 클릭하세요.</p>
                    <p>생성된 스케줄이 여기에 표시됩니다.</p>
                    <br>
                    <p style="color: #3498db; font-size: 14pt;">⚾ KBO 히스토리컬 모드 스케줄 생성기</p>
                </div>
            </body>
            </html>
        """)
        right_layout.addWidget(self.text_browser)
        
        return right_panel

    def apply_preset(self, index):
        if index == 0:
            return  # 직접 설정
        preset_name = self.preset_combo.itemText(index)
        if preset_name in self.presets:
            self.structure_presets = self.presets[preset_name]
            self.division1_input.setValue(self.structure_presets[0])
            self.division2_input.setValue(self.structure_presets[1])

    def update_team_count(self):
        total = self.division1_input.value() + self.division2_input.value()
        self.team_count_label.setText(f"총 팀 수: {total}")

    def check_saturday(self):
        selected_date = self.calendar.selectedDate()
        if selected_date.dayOfWeek() != 6:
            QMessageBox.warning(self, "⚠️ 주의", "개막일은 토요일만 가능합니다!")
            while selected_date.dayOfWeek() != 6:
                selected_date = selected_date.addDays(1)
            self.calendar.setSelectedDate(selected_date)

    def parse_structure(self):
        return [self.division1_input.value(), self.division2_input.value()]

    def generate_html_content(self, schedule, opening_date, num_teams):
        """HTML 내용을 생성하는 함수"""
        import hashlib
        import calendar
        from datetime import date

        html = """<html><head><meta charset="UTF-8"><title>KBO 스케줄</title>
        <style>
        body { 
            font-family: 'Segoe UI', Arial; 
            background-color: #1a1a2e; 
            color: #ecf0f1; 
            margin: 0;
            padding: 20px;
        }
        .header {
            text-align: center;
            margin-bottom: 30px;
            padding: 20px;
            background: linear-gradient(135deg, #2c3e50, #34495e);
            border-radius: 10px;
            box-shadow: 0 4px 6px rgba(0,0,0,0.3);
        }
        .title {
            font-size: 24pt;
            font-weight: bold;
            color: white;
            margin-bottom: 10px;
        }
        .subtitle {
            font-size: 14pt;
            color: #bdc3c7;
        }
        .calendar-container {
            background-color: #2c3e50;
            border-radius: 10px;
            overflow: hidden;
            box-shadow: 0 4px 6px rgba(0,0,0,0.3);
            margin-bottom: 30px;
        }
        .calendar-header {
            background: linear-gradient(135deg, #3498db, #2980b9);
            color: white;
            padding: 15px;
            text-align: center;
            font-size: 18pt;
            font-weight: bold;
        }
        table { 
            border-collapse: collapse; 
            width: 100%;
            background-color: #2c3e50;
        }
        th, td { 
            border: 1px solid #34495e; 
            padding: 12px 8px; 
            vertical-align: top; 
            width: 14.2%; 
            text-align: center;
        }
        th {
            background-color: #34495e;
            color: white;
            font-weight: bold;
            font-size: 12pt;
        }
        .date-number {
            font-weight: bold;
            font-size: 14pt;
            color: #ecf0f1;
            margin-bottom: 8px;
            display: block;
        }
        .game { 
            margin: 4px 0; 
            padding: 6px 8px; 
            border-radius: 6px; 
            color: white; 
            font-size: 10px; 
            font-weight: bold;
            text-align: center;
            box-shadow: 0 2px 4px rgba(0,0,0,0.2);
        }
        .allstar { 
            background: linear-gradient(45deg, #f39c12, #e67e22) !important; 
            color: white !important; 
            font-weight: bold; 
        }
        .empty-day {
            background-color: #34495e;
        }
        .game-day {
            background-color: #2c3e50;
        }
        </style>
        </head>
        <body>
        <div class="header">
            <div class="title">KBO 스케줄</div>
            <div class="subtitle">""" + str(opening_date.year) + """년 시즌</div>
        </div>"""

        def color_for_series(home, away):
            uid = f"{min(home, away)}_{max(home, away)}"
            hex_code = hashlib.md5(uid.encode()).hexdigest()[:6]
            return f"#{hex_code}"

        # 스케줄이 있는 모든 월의 캘린더 생성
        schedule_months = sorted(set((d.year, d.month) for d in schedule))
        cal = calendar.HTMLCalendar(calendar.SUNDAY)
        
        for year, month in schedule_months:
            html += f'<div class="calendar-container">'
            html += f'<div class="calendar-header">{year}년 {month}월</div>'
            html += '<table><tr>'
            headers = ['Sunday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday']
            html += ''.join(f"<th>{h}</th>" for h in headers) + "</tr>"
            month_days = cal.monthdayscalendar(year, month)
            for week in month_days:
                html += "<tr>"
                for day in week:
                    if day == 0:
                        html += '<td class="empty-day"></td>'
                        continue
                    this_date = date(year, month, day)
                    games = schedule.get(this_date, [])
                    cell_class = "game-day" if games else "empty-day"
                    html += f'<td class="{cell_class}"><span class="date-number">{day}</span>'
                    for g in games:
                        if g == ('올스타', '올스타'):
                            html += '<div class="game allstar">🌟 올스타전</div>'
                        else:
                            h, a = g
                            color = color_for_series(h, a)
                            html += f'<div class="game" style="background-color:{color}">{h+1} VS {a+1}</div>'
                    html += "</td>"
                html += "</tr>"
            html += "</table></div>"

        html += "</body></html>"
        return html

    def generate_and_save(self):
        try:
            structure = self.parse_structure()
            num_teams = sum(structure)
            games_between_teams = self.games_input.value()
            allstar_week_n = self.allstar_week_input.value()
            qdate = self.calendar.selectedDate()
            opening_date = qdate.toPyDate()

            allstar_fri, allstar_sat, allstar_sun = get_allstar_dates(opening_date.year, allstar_week_n)

            teams = list(range(num_teams))
            pairings = list(itertools.combinations(teams, 2))
            all_series = []
            for home, away in pairings:
                home_games = games_between_teams // 2
                away_games = games_between_teams - home_games
                for l in generate_series(home_games):
                    all_series.append({'home': home, 'away': away, 'length': l})
                for l in generate_series(away_games):
                    all_series.append({'home': away, 'away': home, 'length': l})

            total_game_days = sum(s['length'] for s in all_series)
            available_dates = get_available_dates(opening_date, allstar_fri, allstar_sat, allstar_sun, total_game_days + 20)

            schedule = generate_schedule(num_teams, opening_date, games_between_teams, allstar_week_n, available_dates)

            # 170일 stretch 기능 주석처리 (필요시 주석 해제)
            # schedule = stretch_schedule(schedule, opening_date, 170, allstar_week_n)

            # HTML 내용 생성 및 UI에 표시
            html_content = self.generate_html_content(schedule, opening_date, num_teams)
            self.html_content = html_content
            self.text_browser.setHtml(html_content)

            # LSDL 파일 자동 저장 (현재 경로) - OOTP 표준 명명 규칙
            # 팀당 경기 수 계산
            games_per_team = games_between_teams * (num_teams - 1)
            
            # OOTP 표준 파일명 생성
            if len(structure) == 2:
                # 2디비전: ILN_BGN_G80_SL1D1T3_D2T3_C_KBO1982.lsdl
                lsdl_filename = f"ILN_BGN_G{games_per_team}_SL1D1T{structure[0]}_D2T{structure[1]}_C_KBO{opening_date.year}.lsdl"
            else:
                # 1디비전: ILN_BGN_G80_SL1D1T6_C_KBO1982.lsdl
                lsdl_filename = f"ILN_BGN_G{games_per_team}_SL1D1T{num_teams}_C_KBO{opening_date.year}.lsdl"
            
            lsdl_path = os.path.join(os.getcwd(), lsdl_filename)
            
            # OOTP 표준 스케줄 타입 생성
            total_games = games_between_teams * (num_teams - 1)
            if len(structure) == 2:
                # 2디비전: ILN_BGN_G80_SL1_D1_T3_D2_T3
                schedule_type = f"ILN_BGN_G{total_games}_SL1_D1_T{structure[0]}_D2_T{structure[1]}"
            else:
                # 1디비전: ILN_BGN_G80_SL1_D1_T6
                schedule_type = f"ILN_BGN_G{total_games}_SL1_D1_T{num_teams}"
            export_schedule_to_ootp_xml(
                schedule,
                opening_date,
                num_teams,
                allstar_sat,
                schedule_type=schedule_type,
                inter_league="0",  # 인터리그 없음 (기본값)
                balanced_games="0",  # 균형잡힌 스케줄 아님 (기본값)
                filename=lsdl_path
            )
            
            QMessageBox.information(self, "✅ 완료", 
                f"스케줄이 성공적으로 생성되었습니다!\n\n"
                f"📅 스케줄: 오른쪽 패널에서 확인 가능\n"
                f"📁 LSDL: {lsdl_filename}\n"
                f"📍 저장 위치: 현재 폴더\n\n"
                f"💡 OOTP에서 사용하려면:\n"
                f"   OOTP 설치 폴더의 schedules 폴더로 복사하세요")
                
        except Exception as e:
            QMessageBox.critical(self, "❌ 오류", f"스케줄 생성 중 오류가 발생했습니다:\n\n{str(e)}")


if __name__ == "__main__":
    app = QApplication(sys.argv)
    gui = SchedulerGUI()
    gui.show()
    sys.exit(app.exec_())
