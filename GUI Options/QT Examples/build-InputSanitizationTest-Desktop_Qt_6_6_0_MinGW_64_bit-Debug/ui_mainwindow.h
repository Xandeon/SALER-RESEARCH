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
#include <QtWidgets/QDoubleSpinBox>
#include <QtWidgets/QLabel>
#include <QtWidgets/QLineEdit>
#include <QtWidgets/QMainWindow>
#include <QtWidgets/QSpinBox>
#include <QtWidgets/QWidget>

QT_BEGIN_NAMESPACE

class Ui_MainWindow
{
public:
    QWidget *centralwidget;
    QLabel *label;
    QLabel *label_2;
    QLineEdit *intCommit;
    QSpinBox *intBox;
    QDoubleSpinBox *doubleSpinBox;
    QLineEdit *doubleCommit;
    QLabel *label_3;
    QLabel *label_4;
    QLabel *label_5;

    void setupUi(QMainWindow *MainWindow)
    {
        if (MainWindow->objectName().isEmpty())
            MainWindow->setObjectName("MainWindow");
        MainWindow->resize(534, 178);
        centralwidget = new QWidget(MainWindow);
        centralwidget->setObjectName("centralwidget");
        label = new QLabel(centralwidget);
        label->setObjectName("label");
        label->setGeometry(QRect(20, 80, 161, 21));
        label_2 = new QLabel(centralwidget);
        label_2->setObjectName("label_2");
        label_2->setGeometry(QRect(20, 120, 161, 21));
        intCommit = new QLineEdit(centralwidget);
        intCommit->setObjectName("intCommit");
        intCommit->setGeometry(QRect(320, 80, 141, 21));
        intCommit->setReadOnly(true);
        intBox = new QSpinBox(centralwidget);
        intBox->setObjectName("intBox");
        intBox->setGeometry(QRect(200, 80, 101, 21));
        intBox->setMaximum(1000);
        doubleSpinBox = new QDoubleSpinBox(centralwidget);
        doubleSpinBox->setObjectName("doubleSpinBox");
        doubleSpinBox->setGeometry(QRect(200, 120, 101, 21));
        doubleSpinBox->setMaximum(1.000000000000000);
        doubleSpinBox->setSingleStep(0.010000000000000);
        doubleCommit = new QLineEdit(centralwidget);
        doubleCommit->setObjectName("doubleCommit");
        doubleCommit->setGeometry(QRect(320, 120, 141, 21));
        doubleCommit->setReadOnly(true);
        label_3 = new QLabel(centralwidget);
        label_3->setObjectName("label_3");
        label_3->setGeometry(QRect(320, 60, 91, 16));
        label_4 = new QLabel(centralwidget);
        label_4->setObjectName("label_4");
        label_4->setGeometry(QRect(200, 60, 81, 16));
        label_5 = new QLabel(centralwidget);
        label_5->setObjectName("label_5");
        label_5->setGeometry(QRect(20, 20, 491, 41));
        label_5->setStyleSheet(QString::fromUtf8("font: 18pt \"Segoe UI\";\n"
"color: rgb(0, 0, 0)"));
        MainWindow->setCentralWidget(centralwidget);

        retranslateUi(MainWindow);

        QMetaObject::connectSlotsByName(MainWindow);
    } // setupUi

    void retranslateUi(QMainWindow *MainWindow)
    {
        MainWindow->setWindowTitle(QCoreApplication::translate("MainWindow", "Input Sanitization Demo", nullptr));
        label->setText(QCoreApplication::translate("MainWindow", "number between 0 and 1000", nullptr));
        label_2->setText(QCoreApplication::translate("MainWindow", "float between 0.000 and 1.000", nullptr));
        label_3->setText(QCoreApplication::translate("MainWindow", "Internal Variable", nullptr));
        label_4->setText(QCoreApplication::translate("MainWindow", "Setting Variable", nullptr));
        label_5->setText(QCoreApplication::translate("MainWindow", "Input Sanitization and Variable Setting Demo", nullptr));
    } // retranslateUi

};

namespace Ui {
    class MainWindow: public Ui_MainWindow {};
} // namespace Ui

QT_END_NAMESPACE

#endif // UI_MAINWINDOW_H
