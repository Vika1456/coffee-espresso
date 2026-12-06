import sys
import sqlite3
import os
from PyQt6 import QtWidgets
from ui_main_form import Ui_MainWindow
from ui_add_edit_form import Ui_AddEditCoffeeForm

if getattr(sys, 'frozen', False):
    BASE_DIR = os.path.dirname(sys.executable)
else:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))

DB_PATH = os.path.join(BASE_DIR, 'data', 'coffee.sqlite')

class AddEditForm(QtWidgets.QDialog, Ui_AddEditCoffeeForm):
    def __init__(self, parent=None, coffee_id=None):
        super().__init__(parent)
        self.setupUi(self)
        self.coffee_id = coffee_id

        if self.coffee_id is not None:
            self.load_data()

        self.btnSave.clicked.connect(self.save_data)

    def load_data(self):
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM coffee WHERE id = ?', (self.coffee_id,))
        row = cursor.fetchone()
        conn.close()

        if row:
            self.lineEditName.setText(row[1])
            self.comboBoxRoast.setCurrentText(row[2])
            self.comboBoxGround.setCurrentText(row[3])
            self.textEditDesc.setText(row[4])
            self.lineEditPrice.setText(str(row[5]))
            self.lineEditVolume.setText(str(row[6]))

    def save_data(self):
        name = self.lineEditName.text()
        roast = self.comboBoxRoast.currentText()
        ground = self.comboBoxGround.currentText()
        desc = self.textEditDesc.toPlainText()
        price = self.lineEditPrice.text()
        volume = self.lineEditVolume.text()

        if not name or not price or not volume:
            QtWidgets.QMessageBox.warning(self, "Ошибка", "Заполните все поля!")
            return

        try:
            price_val = float(price)
            volume_val = int(volume)
        except ValueError:
            QtWidgets.QMessageBox.warning(self, "Ошибка", "Цена и объем должны быть числами!")
            return

        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()

        if self.coffee_id is None:
            cursor.execute(
                'INSERT INTO coffee (name, roast, ground, description, price, volume) VALUES (?, ?, ?, ?, ?, ?)',
                (name, roast, ground, desc, price_val, volume_val))
        else:
            cursor.execute('UPDATE coffee SET name=?, roast=?, ground=?, description=?, price=?, volume=? WHERE id=?',
                           (name, roast, ground, desc, price_val, volume_val, self.coffee_id))

        conn.commit()
        conn.close()
        self.accept()


class CoffeeApp(QtWidgets.QMainWindow, Ui_MainWindow):
    def __init__(self):
        super().__init__()
        self.setupUi(self)
        self.conn = sqlite3.connect(DB_PATH)
        self.cursor = self.conn.cursor()
        self.load_coffee_names()
        self.comboBoxCoffee.currentIndexChanged.connect(self.show_coffee_info)
        self.btnAdd.clicked.connect(self.add_coffee)
        self.btnEdit.clicked.connect(self.edit_coffee)
        self.show_coffee_info()

    def load_coffee_names(self):
        self.cursor.execute('SELECT id, name FROM coffee')
        self.coffee_data = self.cursor.fetchall()
        self.comboBoxCoffee.clear()
        for coffee_id, name in self.coffee_data:
            self.comboBoxCoffee.addItem(name, coffee_id)

    def show_coffee_info(self):
        index = self.comboBoxCoffee.currentIndex()
        if index < 0:
            return

        coffee_id = self.comboBoxCoffee.itemData(index)

        self.cursor.execute('SELECT * FROM coffee WHERE id = ?', (coffee_id,))
        row = self.cursor.fetchone()

        if row:
            info = f"""ID: {row[0]}
            Название: {row[1]}
            Степень обжарки: {row[2]}
            Тип: {row[3]}
            Описание: {row[4]}
            Цена: {row[5]} руб.
            Объем: {row[6]} г."""
            self.textEditInfo.setText(info)

    def add_coffee(self):
        dialog = AddEditForm(self)
        if dialog.exec() == QtWidgets.QDialog.DialogCode.Accepted:
            self.load_coffee_names()
            self.comboBoxCoffee.setCurrentIndex(self.comboBoxCoffee.count() - 1)

    def edit_coffee(self):
        index = self.comboBoxCoffee.currentIndex()
        if index < 0:
            return

        coffee_id = self.comboBoxCoffee.itemData(index)
        dialog = AddEditForm(self, coffee_id)
        if dialog.exec() == QtWidgets.QDialog.DialogCode.Accepted:
            self.load_coffee_names()
            new_index = self.comboBoxCoffee.findData(coffee_id)
            if new_index >= 0:
                self.comboBoxCoffee.setCurrentIndex(new_index)


if __name__ == '__main__':
    app = QtWidgets.QApplication(sys.argv)
    window = CoffeeApp()
    window.show()
    sys.exit(app.exec())
