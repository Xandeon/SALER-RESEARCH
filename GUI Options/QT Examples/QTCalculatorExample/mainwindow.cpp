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

//text box variables

int firstNum, secondNum, result;

void MainWindow::on_buttonAdd_clicked() //event handler for buttonAdd clicked
{
    firstNum = ui->firstNumberLine->text().toInt();
    secondNum = ui->secondNumberLine->text().toInt();
    result = firstNum + secondNum;
    ui->resultLine->setText(QString::number(result));
}


void MainWindow::on_buttonSubtract_clicked()
{
    firstNum = ui->firstNumberLine->text().toInt();
    secondNum = ui->secondNumberLine->text().toInt();
    result = firstNum - secondNum;
    ui->resultLine->setText(QString::number(result));
}


void MainWindow::on_buttonMultiply_clicked()
{
    firstNum = ui->firstNumberLine->text().toInt();
    secondNum = ui->secondNumberLine->text().toInt();
    result = firstNum * secondNum;
    ui->resultLine->setText(QString::number(result));
}


void MainWindow::on_buttonDivide_clicked()
{
    firstNum = ui->firstNumberLine->text().toInt();
    secondNum = ui->secondNumberLine->text().toInt();
    result = firstNum / secondNum;
    ui->resultLine->setText(QString::number(result));
}

