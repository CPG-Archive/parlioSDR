"""Qt user interface of the parlioSDR pin planner."""
import shutil
import sys

from PySide6.QtCore import QPointF, QProcess, QRectF, Qt, Signal
from PySide6.QtGui import QAction, QBrush, QColor, QFont, QPainter, QPainterPath, QPen
from PySide6.QtWidgets import (
    QApplication, QCheckBox, QComboBox, QDialog, QDialogButtonBox, QDoubleSpinBox, QFormLayout,
    QGraphicsPathItem, QGraphicsScene, QGraphicsView, QHBoxLayout, QHeaderView, QInputDialog, QLabel,
    QLineEdit, QListWidget, QMainWindow, QMenu, QMessageBox, QPlainTextEdit, QSpinBox, QSplitter,
    QTableWidget, QTableWidgetItem, QToolBar, QVBoxLayout, QWidget)

from model import DATA_SIGNALS, MAX_GPIO, SIGNALS, pin_findings

ROW, PIN = 24, 16
FREE, NOTE, CAUTION, ETHERNET = "#ffffff", "#b3e5fc", "#ffd59a", "#7e57c2"
COLORS = {"error": "#d32f2f", "warning": "#ef8f00", "info": "#1565c0", None: "#2e7d32"}


def legend():
    """Colour key below the drawing."""
    free = (("free", FREE), ("free, has another function", NOTE), ("free, better avoid", CAUTION),
            ("Ethernet", ETHERNET))
    used = (("ok", COLORS[None]), ("info", COLORS["info"]), ("warning", COLORS["warning"]), ("error", COLORS["error"]))

    def keys(items):
        return " &nbsp; ".join(f'<span style="color:{c};background-color:{c};border:1px solid">&#9608;&#9608;</span>'
                               f"&nbsp;{t}" if c != FREE else f"&#9633;&nbsp;{t}" for t, c in items)

    label = QLabel(f"GPIO: {keys(free)}<br>connected: {keys(used)}")
    label.setWordWrap(True)
    return label


def worst(issues, signal):
    levels = {lvl for lvl, s, _ in issues if s == signal}
    return next((lvl for lvl in ("error", "warning", "info") if lvl in levels), None)


class Canvas(QGraphicsView):
    """Board headers on the left, DAC on the right; drag between a DAC pin and a GPIO to wire."""
    wired = Signal(str, int)

    def __init__(self):
        super().__init__()
        self.setScene(QGraphicsScene(self))
        self.setRenderHint(QPainter.Antialiasing)
        self.setBackgroundBrush(QColor("white"))
        self.board_pins = {}   # gpio -> scene position
        self.dac_pins = {}     # signal -> scene position
        self.drag = None       # (kind, key, rubber band item)

    def text(self, s, x, y, align="left", bold=False, color="#202020", box=False):
        t = self.scene().addSimpleText(s, QFont("Sans", 9, QFont.Bold if bold else QFont.Normal))
        t.setBrush(QColor(color))
        r = t.boundingRect()
        px = x - r.width() if align == "right" else x - r.width() / 2 if align == "center" else x
        t.setPos(px, y - r.height() / 2)
        t.setZValue(3)
        if box:
            bg = self.scene().addRect(QRectF(px - 2, y - r.height() / 2, r.width() + 4, r.height()),
                                      QPen(Qt.NoPen), QBrush(QColor(255, 255, 255, 225)))
            bg.setZValue(2)

    def pin(self, pos, color, key=None, tip=""):
        it = self.scene().addRect(QRectF(pos.x() - PIN / 2, pos.y() - PIN / 2, PIN, PIN),
                                  QPen(QColor("#404040")), QBrush(QColor(color)))
        it.setZValue(4)
        if key:
            it.setData(0, key)
            it.setCursor(Qt.CrossCursor)
        it.setToolTip(tip)

    def show_project(self, board, dac, prj, issues, selected=None):
        sc = self.scene()
        sc.clear()
        self.drag = None
        self.board_pins, self.dac_pins = {}, {}
        used = {g: s for s, g in prj.pins.items() if g >= 0}
        y = 0
        self.text(board.name, 0, y - 6, "center", True)
        for h in board.headers:
            y += 34
            self.text(h["name"], 0, y - 8, "center", color="#606060")
            y += 12
            sc.addRect(QRectF(-24, y - ROW / 2, 48, len(h["rows"]) * ROW), QPen(QColor("#808080")),
                       QBrush(QColor("#f3e9b5"))).setZValue(1)
            for row in h["rows"]:
                for col, p in enumerate(row):
                    if not p:
                        continue
                    x = -12 if col == 0 else 12
                    label = p["label"]
                    gpio = int(label[4:]) if label.startswith("GPIO") and label[4:].isdigit() else None
                    color = {"GND": "#303030", "5V": "#e57373", "VBUS": "#e57373", "VSYS": "#e57373", "3V3": "#ffb74d"}.get(label, "#d0d0d0")
                    tip = f"pin {p['pin']}: {label}"
                    if gpio is not None:
                        sig = used.get(gpio)
                        kinds = {kind for kind, _ in pin_findings(board, gpio)}
                        if sig:
                            color = COLORS[worst(issues, sig)]
                        else:
                            color = CAUTION if "caution" in kinds else NOTE if kinds else FREE
                        if gpio in board.eth_pins():
                            color = ETHERNET
                        self.board_pins[gpio] = QPointF(x, y)
                        for _, text in pin_findings(board, gpio):
                            tip += f"\nGPIO{gpio}{text}"
                        if gpio in board.reserved:
                            label += " !"
                        if sig:
                            label = f"{label}  {sig}" if col else f"{sig}  {label}"
                    self.pin(QPointF(x, y), color, ("gpio", gpio) if gpio is not None else None, tip)
                    self.text(f"{label}  {p['pin']}" if col == 0 else f"{p['pin']}  {label}",
                              -30 if col == 0 else 30, y, "right" if col == 0 else "left", box=True)
                y += ROW
        board_h = y

        x, sigs = 420, DATA_SIGNALS[:dac.bits] + ["DAC_CLK"]
        y0 = max(46, (board_h - len(sigs) * ROW) / 2)
        sc.addRect(QRectF(x, y0 - ROW, 150, (len(sigs) + 1) * ROW), QPen(QColor("#404040")),
                   QBrush(QColor("#dce8f7"))).setZValue(1)
        self.text(dac.title, x + 75, y0 - ROW - 12, "center", True)
        for i, s in enumerate(sigs):
            y = y0 + i * ROW
            name = "CLOCK" if s == "DAC_CLK" else f"D{i}" + (" (LSB)" if i == 0 else " (MSB)" if i == dac.bits - 1 else "")
            pos = QPointF(x, y)
            self.dac_pins[s] = pos
            lvl = worst(issues, s)
            self.pin(pos, COLORS[lvl] if prj.pins.get(s, -1) >= 0 or lvl else "#ffffff", ("sig", s), f"{s} - {name}")
            self.text(f"{name}   {s}", x + 14, y)

        for s in sigs:
            g = prj.pins.get(s, -1)
            if g in self.board_pins:
                color = QColor(COLORS[worst(issues, s)])
                color.setAlpha(255 if s == selected else 120)
                item = sc.addPath(self.curve(self.board_pins[g], self.dac_pins[s]),
                                  QPen(color, 4 if s == selected else 2))
                item.setZValue(5 if s == selected else 1.5)
                item.setAcceptedMouseButtons(Qt.NoButton)
        sc.setSceneRect(sc.itemsBoundingRect().adjusted(-20, -20, 20, 20))

    def fit(self):
        """Scale down (never up) until the whole drawing is visible."""
        self.resetTransform()
        r, v = self.sceneRect(), self.viewport().size()
        if r.width() > 0 and r.height() > 0:
            f = min(1.0, v.width() / r.width(), v.height() / r.height()) * 0.99
            self.scale(f, f)

    def resizeEvent(self, ev):
        super().resizeEvent(ev)
        self.fit()

    @staticmethod
    def curve(a, b):
        path = QPainterPath(a)
        dx = (b.x() - a.x()) / 2
        path.cubicTo(a.x() + dx, a.y(), b.x() - dx, b.y(), b.x(), b.y())
        return path

    def key_at(self, view_pos):
        for it in self.items(view_pos):
            if it.data(0):
                return tuple(it.data(0))
        return None

    def mousePressEvent(self, ev):
        key = self.key_at(ev.position().toPoint())
        if ev.button() == Qt.LeftButton and key:
            kind, k = key
            start = self.board_pins[k] if kind == "gpio" else self.dac_pins[k]
            band = QGraphicsPathItem()
            band.setPen(QPen(QColor("#000000"), 2, Qt.DashLine))
            band.setZValue(10)
            self.scene().addItem(band)
            self.drag = (kind, k, band, start)
            return
        super().mousePressEvent(ev)

    def mouseMoveEvent(self, ev):
        if self.drag:
            self.drag[2].setPath(self.curve(self.drag[3], self.mapToScene(ev.position().toPoint())))
            return
        super().mouseMoveEvent(ev)

    def mouseReleaseEvent(self, ev):
        if not self.drag:
            return super().mouseReleaseEvent(ev)
        kind, k, band, _ = self.drag
        self.drag = None
        self.scene().removeItem(band)
        target = self.key_at(ev.position().toPoint())
        if target and target[0] != kind:
            sig, gpio = (k, target[1]) if kind == "sig" else (target[1], k)
            self.wired.emit(sig, gpio)

    def contextMenuEvent(self, ev):
        key = self.key_at(ev.pos())
        if key and key[0] == "sig":
            menu = QMenu(self)
            menu.addAction(f"Disconnect {key[1]}", lambda: self.wired.emit(key[1], -1))
            menu.exec(ev.globalPos())

    def wheelEvent(self, ev):
        if ev.modifiers() & Qt.ControlModifier:
            f = 1.15 if ev.angleDelta().y() > 0 else 1 / 1.15
            self.scale(f, f)
        else:
            super().wheelEvent(ev)


class FormDialog(QDialog):
    def __init__(self, parent, title):
        super().__init__(parent)
        self.setWindowTitle(title)
        self.form = QFormLayout(self)

    def finish(self):
        bb = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        bb.accepted.connect(self.accept)
        bb.rejected.connect(self.reject)
        self.form.addRow(bb)


class MainWindow(QMainWindow):
    def __init__(self, repo):
        super().__init__()
        self.repo, self.prj, self.dirty, self.selected = repo, None, False, None
        self.resize(1280, 900)

        bar = QToolBar()
        bar.setMovable(False)
        self.addToolBar(bar)
        for text, fn in (("New project", self.new_project), ("Open…", self.open_project),
                         ("Save + generate", self.generate), ("Build", self.build),
                         ("New board…", self.new_board), ("New DAC…", self.new_dac)):
            a = QAction(text, self)
            a.triggered.connect(fn)
            bar.addAction(a)

        self.name = QLineEdit("my_project")
        self.board_box, self.dac_box = QComboBox(), QComboBox()
        top = QHBoxLayout()
        for label, w in (("Project", self.name), ("Board", self.board_box), ("DAC", self.dac_box)):
            top.addWidget(QLabel(label))
            top.addWidget(w, 1)

        self.canvas = Canvas()
        self.canvas.wired.connect(self.wire)
        self.table = QTableWidget(len(SIGNALS), 4)
        self.table.setHorizontalHeaderLabels(["Signal", "GPIO", "Header", "Status"])
        self.table.verticalHeader().hide()
        self.table.horizontalHeader().setSectionResizeMode(3, QHeaderView.Stretch)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.currentCellChanged.connect(self.select_row)
        self.gpio_boxes = []     # one combo per row, reused: they must survive their own change signal
        for r, s in enumerate(SIGNALS):
            box = QComboBox()
            box.activated.connect(lambda _, s=s, b=box: self.wire(s, b.currentData()))
            self.table.setCellWidget(r, 1, box)
            self.gpio_boxes.append(box)
        self.issues = QListWidget()

        right = QSplitter(Qt.Vertical)
        right.addWidget(self.table)
        right.addWidget(self.issues)
        right.setSizes([600, 250])
        drawing = QWidget()
        dv = QVBoxLayout(drawing)
        dv.setContentsMargins(0, 0, 0, 0)
        dv.addWidget(self.canvas, 1)
        dv.addWidget(legend())
        split = QSplitter()
        split.addWidget(drawing)
        split.addWidget(right)
        split.setSizes([760, 520])
        central = QWidget()
        v = QVBoxLayout(central)
        v.addLayout(top)
        v.addWidget(split, 1)
        self.setCentralWidget(central)

        self.log, self.proc = None, None
        self.board_box.currentIndexChanged.connect(self.board_changed)
        self.dac_box.currentIndexChanged.connect(self.dac_changed)
        self.name.textEdited.connect(self.name_changed)
        self.reload_lists()
        self.start(self.repo.new_project("my_project", self.board_box.currentData(), self.dac_box.currentData()))

    # ---- state -----------------------------------------------------------
    def reload_lists(self, board=None, dac=None):
        self.boards, self.dacs = self.repo.boards(), self.repo.dacs()
        for box, items, want in ((self.board_box, {k: b.name for k, b in self.boards.items()}, board or "module_dev_kit"),
                                 (self.dac_box, {k: d.title for k, d in self.dacs.items()}, dac or "ad9744")):
            box.blockSignals(True)
            box.clear()
            for k, title in items.items():
                box.addItem(title, k)
            box.setCurrentIndex(max(0, box.findData(want)))
            box.blockSignals(False)

    def start(self, prj, dirty=False):
        self.prj, self.dirty, self.selected = prj, dirty, None
        self.name.setText(prj.name)
        for box, key in ((self.board_box, prj.board), (self.dac_box, prj.dac)):
            box.blockSignals(True)
            box.setCurrentIndex(box.findData(key))
            box.blockSignals(False)
        self.refresh()
        self.canvas.fit()

    def showEvent(self, ev):
        super().showEvent(ev)
        self.canvas.fit()

    def refresh(self):
        prj, board, dac = self.prj, self.boards[self.prj.board], self.dacs[self.prj.dac]
        issues = self.repo.validate(prj)
        self.canvas.show_project(board, dac, prj, issues, self.selected)
        pos = board.header_positions()
        gpios = sorted(set(pos) | {g for g in prj.pins.values() if g >= 0}) if pos else list(range(MAX_GPIO + 1))
        self.table.blockSignals(True)
        for r, s in enumerate(SIGNALS):
            g = prj.pins.get(s, -1)
            unused = s in DATA_SIGNALS[dac.bits:] or s == "ADC_CLK"
            box = self.gpio_boxes[r]
            box.clear()
            box.addItem("-", -1)
            for x in gpios:
                box.addItem(f"GPIO{x}", x)
            box.setCurrentIndex(box.findData(g))
            level = worst(issues, s)
            texts = [t for lvl, sig, t in issues if sig == s and lvl == level]
            status = texts[0] if texts else ("not used by this DAC" if unused else "ok" if g >= 0 else "not connected")
            for c, value in ((0, s), (2, pos.get(g, "")), (3, status)):
                item = QTableWidgetItem(value)
                item.setFlags(Qt.ItemIsEnabled | Qt.ItemIsSelectable)
                item.setToolTip(value)
                if unused:
                    item.setForeground(QColor("#808080"))
                if c == 3 and level:
                    item.setForeground(QColor(COLORS[level]))
                self.table.setItem(r, c, item)
        self.table.blockSignals(False)
        self.issues.clear()
        for level, _, text in sorted(issues, key=lambda i: ("error", "warning", "info").index(i[0])):
            self.issues.addItem(f"{level}: {text}")
            self.issues.item(self.issues.count() - 1).setForeground(QColor(COLORS[level]))
        if not issues:
            self.issues.addItem("no problems found")
        self.setWindowTitle(f"parlioSDR pin planner - {prj.name}{' *' if self.dirty else ''}")

    def wire(self, signal, gpio):
        if self.prj.pins.get(signal, -1) == gpio:
            return
        self.prj.assign(signal, gpio)
        self.dirty, self.selected = True, signal
        self.refresh()

    def select_row(self, row, _col, old_row, _old_col):
        if row >= 0 and row != old_row:
            self.selected = SIGNALS[row]
            board, dac = self.boards[self.prj.board], self.dacs[self.prj.dac]
            self.canvas.show_project(board, dac, self.prj, self.repo.validate(self.prj), self.selected)

    def name_changed(self, text):
        self.prj.name, self.dirty = text.strip(), True
        self.setWindowTitle(f"parlioSDR pin planner - {self.prj.name} *")

    def board_changed(self):
        board = self.board_box.currentData()
        if self.dirty and not self.ask("Changing the board loads its default wiring. Discard yours?"):
            self.board_box.blockSignals(True)
            self.board_box.setCurrentIndex(self.board_box.findData(self.prj.board))
            self.board_box.blockSignals(False)
            return
        self.start(self.repo.new_project(self.prj.name, board, self.prj.dac))

    def dac_changed(self):
        self.prj.dac, self.dirty = self.dac_box.currentData(), True
        self.refresh()

    # ---- actions ---------------------------------------------------------
    def ask(self, text):
        return QMessageBox.question(self, "Pin planner", text) == QMessageBox.Yes

    def error(self, text):
        QMessageBox.warning(self, "Pin planner", str(text))

    def keep_changes(self):
        return not self.dirty or self.ask("Discard the unsaved wiring?")

    def new_project(self):
        if self.keep_changes():
            self.start(self.repo.new_project("my_project", self.board_box.currentData(), self.dac_box.currentData()))

    def open_project(self):
        names = self.repo.projects()
        if not names:
            return self.error("There is no saved project yet.")
        if not self.keep_changes():
            return
        name, ok = QInputDialog.getItem(self, "Open project", "Project", names, 0, False)
        if ok:
            try:
                prj = self.repo.load_project(name)
                if prj.board not in self.boards or prj.dac not in self.dacs:
                    raise ValueError(f"board '{prj.board}' or DAC '{prj.dac}' does not exist")
                self.start(prj)
            except (OSError, ValueError, KeyError) as e:
                self.error(e)

    def generate(self):
        try:
            exists = self.prj.name in self.repo.projects()
            if exists and self.dirty and not self.ask(f"Overwrite project '{self.prj.name}'?"):
                return False
            d = self.repo.generate(self.prj)
        except (OSError, ValueError) as e:
            self.error(e)
            return False
        self.dirty = False
        self.refresh()
        self.statusBar().showMessage(f"written to {d}    build: {self.repo.build_command(self.prj)}")
        return True

    def build(self):
        if self.proc and self.proc.state() != QProcess.NotRunning:
            return self.log.show()
        if not self.generate():
            return
        idf = shutil.which("idf.py")
        if self.log is None:
            self.log = QPlainTextEdit()
            self.log.setReadOnly(True)
            self.log.setWindowTitle("Build")
            self.log.resize(900, 500)
        self.log.setPlainText(f"{self.repo.build_command(self.prj)}\n")
        self.log.show()
        if not idf:
            self.log.appendPlainText("\nidf.py is not in the PATH. Run the command above in an ESP-IDF terminal,\n"
                                     f"inside {self.repo.root}, or start the pin planner from such a terminal.")
            return
        self.proc = QProcess(self)
        self.proc.setWorkingDirectory(str(self.repo.root))
        self.proc.setProcessChannelMode(QProcess.MergedChannels)
        self.proc.readyReadStandardOutput.connect(
            lambda: self.log.appendPlainText(bytes(self.proc.readAllStandardOutput()).decode(errors="replace").rstrip()))
        self.proc.finished.connect(lambda code, _: self.log.appendPlainText(f"\nfinished, exit code {code}"))
        self.proc.errorOccurred.connect(lambda _: self.log.appendPlainText(self.proc.errorString()))
        if sys.platform == "win32":
            self.proc.start("cmd", ["/c", idf, *self.repo.build_args(self.prj)])
        else:
            self.proc.start(idf, self.repo.build_args(self.prj))

    def new_dac(self):
        dlg = FormDialog(self, "New DAC")
        ident, title = QLineEdit(), QLineEdit()
        ident.setPlaceholderText("e.g. dac5662")
        bits, clk = QComboBox(), QDoubleSpinBox()
        bits.addItems(["8", "10", "12", "14", "16"])
        bits.setCurrentText("12")
        clk.setRange(1, 40)
        clk.setValue(40)
        offset, rising = QCheckBox("offset binary (unsigned)"), QCheckBox("latches on the rising clock edge")
        offset.setChecked(True)
        rising.setChecked(True)
        for label, w in (("Folder name", ident), ("Title", title), ("Bits", bits), ("Max. clock / MHz", clk),
                         ("", offset), ("", rising)):
            dlg.form.addRow(label, w)
        dlg.finish()
        while dlg.exec() == QDialog.Accepted:
            try:
                self.repo.create_dac(ident.text().strip(), title.text(), int(bits.currentText()),
                                     offset.isChecked(), rising.isChecked(), clk.value())
            except (OSError, ValueError) as e:
                self.error(e)
                continue
            self.prj.dac, self.dirty = ident.text().strip(), True
            self.reload_lists(self.prj.board, self.prj.dac)
            self.refresh()
            break

    def new_board(self):
        if not self.keep_changes():
            return
        dlg = FormDialog(self, "New board")
        ident, name, tpl = QLineEdit(), QLineEdit(), QComboBox()
        for k, b in self.boards.items():
            tpl.addItem(b.name, k)
        phy, ldo = QSpinBox(), QSpinBox()
        phy.setRange(0, 31)
        phy.setValue(1)
        ldo.setRange(1800, 3300)
        ldo.setSingleStep(100)
        ldo.setValue(3300)
        pins = QPlainTextEdit()
        pins.setPlaceholderText("one header row per line: left right\n3V3 5V\nGPIO7 GND\nGPIO8 GPIO23\n\n"
                                "(empty line = next header)")
        pins.setMinimumSize(360, 300)
        for label, w in (("Folder name", ident), ("Board name", name), ("Ethernet pins like", tpl),
                         ("PHY address", phy), ("I/O voltage / mV", ldo), ("Pin headers", pins)):
            dlg.form.addRow(label, w)
        dlg.finish()
        while dlg.exec() == QDialog.Accepted:
            try:
                self.repo.create_board(ident.text().strip(), name.text(), tpl.currentData(), pins.toPlainText(),
                                       ldo.value(), phy.value())
            except (OSError, ValueError) as e:
                self.error(e)
                continue
            key = ident.text().strip()
            self.reload_lists(key, self.prj.dac)
            self.start(self.repo.new_project(self.prj.name, key, self.prj.dac), dirty=True)
            break

    def closeEvent(self, ev):
        if self.keep_changes():
            ev.accept()
        else:
            ev.ignore()


def run(repo):
    app = QApplication(sys.argv[:1])
    win = MainWindow(repo)
    win.show()
    return app.exec()
