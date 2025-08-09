from PyQt5.QtWidgets import (
    QApplication, QWidget, QPushButton, QLabel, QVBoxLayout, QGridLayout,
    QCheckBox, QTextEdit, QProgressBar, QHBoxLayout, QSizePolicy, QTabWidget,
    QSplitter, QScrollArea, QStackedWidget
)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont
import sys
import os
import matplotlib
matplotlib.use('Qt5Agg')
import matplotlib.pyplot as plt
plt.rcParams['font.sans-serif'] = ['SimHei']
plt.rcParams['axes.unicode_minus'] = False
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
sys.path.append(os.path.join(os.path.dirname(__file__), '../audio_test'))

import numpy as np
import importlib.util
play_wav = importlib.import_module('play_wav').play_wav
record_audio = importlib.import_module('record').record_audio
calc_thd = importlib.import_module('analyze').calc_thd

channels = [
    "Front Left", "Front Right", "Center", "LFE",
    "Surround Left", "Surround Right", "Rear Left", "Rear Right",
    "Top Front Left", "Top Front Right", "Top Rear Left", "Top Rear Right"
]
channel_abbreviations = ["FL", "FR", "C", "LFE", "SL", "SR", "RL", "RR", "TFL", "TFR", "TRL", "TRR"]
positions = [
    (2,0), (2,4), (2,2), (3,2),
    (3,0), (3,4), (4,0), (4,4),
    (1,0), (1,4), (0,1), (0,3)
]
test_types = [
    ("常规测试", "test_wavs/{ch}_test.wav"),
    ("粉红噪声", "test_wavs/PinkNoise-{ch}.wav"),
    ("频率扫描", "test_wavs/Sweep-{ch}.wav"),
    ("低频测试", "test_wavs/LFE_Sweep.wav")
]

class MplCanvas(FigureCanvas):
    def __init__(self, parent=None, width=4, height=2, dpi=100):
        fig = Figure(figsize=(width, height), dpi=dpi, facecolor='#2E3440')
        self.axes = fig.add_subplot(111, facecolor='#2E3440')
        super().__init__(fig)
        self.setParent(parent)
        self.update_theme()
        fig.tight_layout()

    def update_theme(self):
        self.axes.xaxis.label.set_color('#D8DEE9')
        self.axes.yaxis.label.set_color('#D8DEE9')
        self.axes.tick_params(axis='x', colors='#D8DEE9', labelsize=10)
        self.axes.tick_params(axis='y', colors='#D8DEE9', labelsize=10)
        for spine in self.axes.spines.values():
            spine.set_edgecolor('#D8DEE9')
        self.axes.title.set_color('#D8DEE9')
        self.draw()

class VoiceQApp(QWidget):
    def __init__(self):
        super().__init__()
        self.results = {t[0]: {} for t in test_types}
        self.spectrums = {t[0]: {} for t in test_types}
        self.is_playing = False
        self.current_play_idx = None
        self.init_ui()

    def init_ui(self):
        self.setWindowTitle("家庭影院声道检测工具")
        self.setMinimumSize(1400, 800)

        main_layout = QHBoxLayout(self)
        splitter = QSplitter(Qt.Horizontal)
        
        # 1. Create all widgets first
        self.status_label = QLabel("请选择声道进行测试")
        self.canvas = MplCanvas(self, width=8, height=4, dpi=100)
        self.chart_canvas = MplCanvas(self, width=8, height=4, dpi=100)
        self.tab_widget = QTabWidget()
        self.speaker_grid_widget = QWidget()
        self.speaker_grid_widget.setObjectName("SpeakerGrid")
        self.record_checkbox = QCheckBox("自动录音并分析")
        self.record_checkbox.setChecked(True)
        self.progress = QProgressBar()
        self.report_label = QLabel()
        self.report_area = QScrollArea()
        self.status_progress_stack = QStackedWidget()
        
        # 2. Configure widgets and layouts
        left_panel = QWidget()
        left_layout = QVBoxLayout(left_panel)
        
        for name, _ in test_types:
            self.tab_widget.addTab(QWidget(), name)
        
        grid = QGridLayout(self.speaker_grid_widget)
        self.buttons = []
        for idx, ch_abbr in enumerate(channel_abbreviations):
            btn = QPushButton(ch_abbr)
            btn.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
            btn.setCheckable(True)
            btn.clicked.connect(lambda _, i=idx: self.test_channel(i))
            self.buttons.append(btn)
            grid.addWidget(btn, *positions[idx])
        grid.setSpacing(15)
        
        option_layout = QHBoxLayout()
        option_layout.addWidget(self.record_checkbox)
        option_layout.addStretch()
        
        charts_layout = QHBoxLayout()
        charts_layout.addWidget(self.canvas)
        charts_layout.addWidget(self.chart_canvas)
        
        left_layout.addWidget(self.tab_widget)
        left_layout.addWidget(self.speaker_grid_widget)
        left_layout.addLayout(option_layout)
        
        self.status_progress_stack.addWidget(self.status_label)
        self.status_progress_stack.addWidget(self.progress)
        left_layout.addWidget(self.status_progress_stack)

        left_layout.addLayout(charts_layout)
        left_layout.setStretchFactor(left_layout.itemAt(left_layout.count() - 1), 1)
        
        right_panel = QWidget()
        right_layout = QVBoxLayout(right_panel)
        report_title = QLabel("评估报告")
        font = report_title.font()
        font.setPointSize(12)
        font.setBold(True)
        report_title.setFont(font)
        
        self.report_label.setWordWrap(True)
        self.report_label.setAlignment(Qt.AlignTop)
        self.report_area.setWidgetResizable(True)
        self.report_area.setWidget(self.report_label)
        
        right_layout.addWidget(report_title)
        right_layout.addWidget(self.report_area)
        
        splitter.addWidget(left_panel)
        splitter.addWidget(right_panel)
        splitter.setSizes([950, 450])
        main_layout.addWidget(splitter)

        # 3. Connect signals after all widgets are created
        self.tab_widget.currentChanged.connect(self.switch_test_type)
        self.switch_test_type(0) # Manually trigger initial state
        self.setLayout(main_layout)

    def switch_test_type(self, idx):
        self.current_test_type = idx
        if self.status_label:
            test_type_name = test_types[idx][0]
            self.status_label.setText(f"当前测试类型：{test_type_name}")

            # Handle LFE test case
            is_lfe_test = (test_type_name == "低频测试")
            lfe_idx = channels.index("LFE")
            for i, btn in enumerate(self.buttons):
                if is_lfe_test:
                    btn.setEnabled(i == lfe_idx)
                else:
                    btn.setEnabled(True)

            self.update_chart(test_type_name)
            self.update_report()

    def test_channel(self, idx):
        ch = channels[idx]
        test_type_name, file_tpl = test_types[self.current_test_type]
        file_path = os.path.join(os.path.dirname(__file__), '..', file_tpl.format(ch=ch.replace(' ', '_')))
        
        import sounddevice as sd
        if self.is_playing and self.current_play_idx == idx:
            sd.stop()
            self.is_playing = False
            self.buttons[idx].setChecked(False)
            self.speaker_grid_widget.setEnabled(True)
            self.record_checkbox.setEnabled(True)
            self.status_label.setText(f"{test_type_name} - {ch} 播放已停止")
            return

        self.is_playing = True
        self.current_play_idx = idx
        self.buttons[idx].setChecked(True)
        self.speaker_grid_widget.setEnabled(False)
        self.buttons[idx].setEnabled(True)
        self.record_checkbox.setEnabled(False)
        self.status_label.setText(f"正在测试：{test_type_name} - {ch}")
        QApplication.processEvents()
        play_wav(file_path)
        self.is_playing = False
        QApplication.processEvents()

        if self.record_checkbox.isChecked():
            self.run_analysis(ch, test_type_name)
        else:
            self.results[test_type_name][ch] = "手动听辨"
        
        self.status_label.setText(f"{test_type_name} - {ch}测试完成")
        self.buttons[idx].setChecked(False)
        self.speaker_grid_widget.setEnabled(True)
        self.record_checkbox.setEnabled(True)
        self.update_report()

    def run_analysis(self, ch, test_type_name):
        self.status_progress_stack.setCurrentWidget(self.progress)
        self.progress.setValue(20)
        QApplication.processEvents()
        audio = record_audio()
        self.progress.setValue(60)
        QApplication.processEvents()

        self.canvas.axes.clear()
        N = len(audio)
        fs = 48000
        from scipy.fft import fft
        yf = fft(audio)
        xf = np.linspace(0.0, fs/2, N//2)
        spectrum = 2.0/N * np.abs(yf[:N//2])
        self.spectrums[test_type_name][ch] = (xf, spectrum)

        plot_color = {'常规测试': '#B48EAD', '粉红噪声': '#EBCB8B', '频率扫描': '#88C0D0', '低频测试': '#A3BE8C'}.get(test_type_name)
        self.canvas.axes.plot(xf, spectrum, color=plot_color)
        self.canvas.axes.set_title(f"{ch} - {test_type_name} 频谱分析", fontsize=14)
        self.canvas.axes.set_xlabel("频率 (Hz)", fontsize=12)
        self.canvas.axes.set_ylabel("幅值", fontsize=12)
        self.canvas.update_theme()

        thd = calc_thd(audio)
        self.progress.setValue(100)
        self.results[test_type_name][ch] = thd
        self.status_progress_stack.setCurrentWidget(self.status_label)
        self.update_chart(test_type_name)

    def update_chart(self, test_type_name):
        self.chart_canvas.axes.clear()
        vals = self.results[test_type_name]
        
        if test_type_name in ["粉红噪声", "常规测试"]:
            for ch, (xf, spectrum) in self.spectrums.get(test_type_name, {}).items():
                self.chart_canvas.axes.plot(xf, spectrum, label=ch)
            if self.spectrums.get(test_type_name):
                legend = self.chart_canvas.axes.legend(fontsize=10)
                for text in legend.get_texts():
                    text.set_color("#D8DEE9")
            self.chart_canvas.axes.set_title("各声道频响曲线对比", fontsize=14)
        else:
            thd_vals = [vals.get(ch, 0) if isinstance(vals.get(ch), float) else 0 for ch in channels]
            self.chart_canvas.axes.bar(range(len(channels)), thd_vals, tick_label=channel_abbreviations)
            self.chart_canvas.axes.set_title("各声道THD检测柱状图", fontsize=14)
        
        self.chart_canvas.axes.set_xlabel("声道", fontsize=12)
        self.chart_canvas.axes.set_ylabel("幅值 / THD", fontsize=12)
        self.chart_canvas.update_theme()

    def update_report(self):
        base = {
            "常规测试": "THD<0.05为正常，建议各声道THD接近且无明显异常。",
            "粉红噪声": "频响曲线应平滑且各声道音色一致，无明显凹凸或异常峰值。",
            "频率扫描": "THD低且无明显共振点，频响均匀，无异响。",
            "低频测试": "低频响应均匀，THD低，无驻波或嗡嗡声。"
        }
        report = ""
        for test_name, _ in test_types:
            vals = self.results[test_name]
            if not vals: continue
            report += f"<h3>【{test_name}】</h3>"
            report += f"<p><i>评价基准：{base[test_name]}</i></p>"
            for ch in channels:
                val = vals.get(ch)
                if val is None: continue
                if isinstance(val, float):
                    status_color = "#A3BE8C" if val < 0.05 else "#BF616A"
                    status_text = "正常" if val < 0.05 else "失真偏高"
                    report += f"<p><b>{ch}:</b> THD={val:.4f} (<font color='{status_color}'>{status_text}</font>)</p>"
                else:
                    report += f"<p><b>{ch}:</b> {val}</p>"
            report += "<hr>"
        self.report_label.setText(report if report else "无评估报告")

if __name__ == "__main__":
    app = QApplication(sys.argv)
    qss_path = os.path.join(os.path.dirname(__file__), 'style.qss')
    with open(qss_path, 'r', encoding='utf-8') as f:
        app.setStyleSheet(f.read())
    window = VoiceQApp()
    window.show()
    sys.exit(app.exec_())
