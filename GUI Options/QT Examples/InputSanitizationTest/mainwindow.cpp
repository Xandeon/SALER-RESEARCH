#include "mainwindow.h"
#include "ui_mainwindow.h"

MainWindow::MainWindow(QWidget *parent)
    : QMainWindow(parent)
    , ui(new Ui::MainWindow)
{
    ui->setupUi(this);
}

MainWindow::~MainWindow()
{
    delete ui;
}

int intBoxValue;
double doubleBoxValue;

//Event Handlers for int spin box example ----------------------------------
void MainWindow::on_intBox_editingFinished()
{
    intBoxValue = ui->intBox->value();
    ui->intCommit->setText(QString::number(intBoxValue));
}

void MainWindow::on_intBox_valueChanged(int arg1)
{
    intBoxValue = ui->intBox->value();
    ui->intCommit->setText(QString::number(intBoxValue));
}

//Event Handlers for double spin box example -------------------------------
void MainWindow::on_doubleSpinBox_editingFinished()
{
    doubleBoxValue = ui->doubleSpinBox->value();
    ui->doubleCommit->setText(QString::number(doubleBoxValue));
}

void MainWindow::on_doubleSpinBox_valueChanged(double arg1)
{
    doubleBoxValue = ui->doubleSpinBox->value();
    ui->doubleCommit->setText(QString::number(doubleBoxValue));
}

