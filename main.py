import sys
import sqlite3
from PyQt6 import QtWidgets, uic

class CoffeeApp(QtWidgets.QMainWindow):
    def __init__(self):
        super().__init__()
        uic.loadUi('main.ui', self)
        self.conn = sqlite3.connect('coffee.sqlite')
        self.cursor = self.conn.cursor()
        self.load_coffee_names()
        self.comboBoxCoffee.currentIndexChanged.connect(self.show_coffee_info)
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

if __name__ == '__main__':
    app = QtWidgets.QApplication(sys.argv)
    window = CoffeeApp()
    window.show()
    sys.exit(app.exec())
