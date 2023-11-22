/********************************************************************************
** Form generated from reading UI file 'mainwindow.ui'
**
** Created by: Qt User Interface Compiler version 6.6.0
**
** WARNING! All changes made in this file will be lost when recompiling UI file!
********************************************************************************/

#ifndef UI_MAINWINDOW_H
#define UI_MAINWINDOW_H

#include <QtCore/QVariant>
#include <QtWidgets/QApplication>
#include <QtWidgets/QLabel>
#include <QtWidgets/QLineEdit>
#include <QtWidgets/QMainWindow>
#include <QtWidgets/QPushButton>
#include <QtWidgets/QWidget>

QT_BEGIN_NAMESPACE

class Ui_MainWindow
{
public:
    QWidget *centralwidget;
    QLabel *firstNumberLabel;
    QLabel *secondNumberLabel;
    QLineEdit *firstNumberLine;
    QLineEdit *secondNumberLine;
    QPushButton *buttonAdd;
    QPushButton *buttonSubtract;
    QPushButton *buttonMultiply;
    QPushButton *buttonDivide;
    QLabel *operationLabel;
    QLabel *resultLabel;
    QLineEdit *resultLine;

    void setupUi(QMainWindow *MainWindow)
    {
        if (MainWindow->objectName().isEmpty())
            MainWindow->setObjectName("MainWindow");
        MainWindow->resize(551, 314);
        centralwidget = new QWidget(MainWindow);
        centralwidget->setObjectName("centralwidget");
        firstNumberLabel = new QLabel(centralwidget);
        firstNumberLabel->setObjectName("firstNumberLabel");
        firstNumberLabel->setGeometry(QRect(90, 60, 81, 21));
        secondNumberLabel = new QLabel(centralwidget);
        secondNumberLabel->setObjectName("secondNumberLabel");
        secondNumberLabel->setGeometry(QRect(90, 90, 101, 21));
        firstNumberLine = new QLineEdit(centralwidget);
        firstNumberLine->setObjectName("firstNumberLine");
        firstNumberLine->setGeometry(QRect(200, 60, 191, 24));
        secondNumberLine = new QLineEdit(centralwidget);
        secondNumberLine->setObjectName("secondNumberLine");
        secondNumberLine->setGeometry(QRect(200, 90, 191, 24));
        buttonAdd = new QPushButton(centralwidget);
        buttonAdd->setObjectName("buttonAdd");
        buttonAdd->setGeometry(QRect(200, 130, 41, 41));
        buttonSubtract = new QPushButton(centralwidget);
        buttonSubtract->setObjectName("buttonSubtract");
        buttonSubtract->setGeometry(QRect(250, 130, 41, 41));
        buttonMultiply = new QPushButton(centralwidget);
        buttonMultiply->setObjectName("buttonMultiply");
        buttonMultiply->setGeometry(QRect(300, 130, 41, 41));
        buttonDivide = new QPushButton(centralwidget);
        buttonDivide->setObjectName("buttonDivide");
        buttonDivide->setGeometry(QRect(350, 130, 41, 41));
        operationLabel = new QLabel(centralwidget);
        operationLabel->setObjectName("operationLabel");
        operationLabel->setGeometry(QRect(90, 140, 101, 21));
        resultLabel = new QLabel(centralwidget);
        resultLabel->setObjectName("resultLabel");
        resultLabel->setGeometry(QRect(90, 190, 101, 21));
        resultLine = new QLineEdit(centralwidget);
        resultLine->setObjectName("resultLine");
        resultLine->setGeometry(QRect(200, 190, 191, 24));
        resultLine->setReadOnly(true);
        MainWindow->setCentralWidget(centralwidget);

        retranslateUi(MainWindow);

        QMetaObject::connectSlotsByName(MainWindow);
    } // setupUi

    void retranslateUi(QMainWindow *MainWindow)
    {
        MainWindow->setWindowTitle(QCoreApplication::translate("MainWindow", "MainWindow", nullptr));
        firstNumberLabel->setText(QCoreApplication::translate("MainWindow", "First Number:", nullptr));
        secondNumberLabel->setText(QCoreApplication::translate("MainWindow", "Second Number:", nullptr));
        buttonAdd->setText(QCoreApplication::translate("MainWindow", "+", nullptr));
        buttonSubtract->setText(QCoreApplication::translate("MainWindow", "-", nullptr));
        buttonMultiply->setText(QCoreApplication::translate("MainWindow", "*", nullptr));
        buttonDivide->setText(QCoreApplication::translate("MainWindow", "/", nullptr));
        operationLabel->setText(QCoreApplication::translate("MainWindow", "Operation:", nullptr));
        resultLabel->setText(QCoreApplication::translate("MainWindow", "Result:", nullptr));
    } // retranslateUi

};

namespace Ui {
    class MainWindow: public Ui_MainWindow {};
} // namespace Ui

QT_END_NAMESPACE

#endif // UI_MAINWINDOW_H
