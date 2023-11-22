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
#include <QtWidgets/QCheckBox>
#include <QtWidgets/QLabel>
#include <QtWidgets/QLineEdit>
#include <QtWidgets/QMainWindow>
#include <QtWidgets/QWidget>

QT_BEGIN_NAMESPACE

class Ui_MainWindow
{
public:
    QWidget *centralwidget;
    QCheckBox *tSwitch;
    QLineEdit *tSwitchState;
    QLabel *label;
    QLineEdit *tSwitchState_2;
    QCheckBox *tSwitch_2;
    QLabel *label_dog_gif;
    QCheckBox *tSwitch_3;
    QLineEdit *tSwitchState_3;

    void setupUi(QMainWindow *MainWindow)
    {
        if (MainWindow->objectName().isEmpty())
            MainWindow->setObjectName("MainWindow");
        MainWindow->resize(622, 259);
        centralwidget = new QWidget(MainWindow);
        centralwidget->setObjectName("centralwidget");
        tSwitch = new QCheckBox(centralwidget);
        tSwitch->setObjectName("tSwitch");
        tSwitch->setGeometry(QRect(20, 60, 131, 41));
        tSwitch->setStyleSheet(QString::fromUtf8("QCheckBox {\n"
"    spacing: 5px;\n"
"	\n"
"	font: 9pt \"Segoe UI\";\n"
"	color: rgb(0, 0, 0);\n"
"}\n"
"\n"
"QCheckBox::indicator {\n"
"    width: 65px;\n"
"    height: 45 px;\n"
"}\n"
"\n"
"QCheckBox::indicator:unchecked{\n"
"	image: url(:/switchOff.png)\n"
"}\n"
"\n"
"QCheckBox::indicator:unchecked:hover{\n"
"	image: url(:/switchOffHovered.png)\n"
"}\n"
"\n"
"QCheckBox::indicator:checked{\n"
"	image: url(:/switchOn.png)\n"
"}\n"
"\n"
"QCheckBox::indicator:checked:hover{\n"
"	image: url(:/switchOnHovered.png)\n"
"}"));
        tSwitch->setIconSize(QSize(5, 5));
        tSwitch->setChecked(false);
        tSwitchState = new QLineEdit(centralwidget);
        tSwitchState->setObjectName("tSwitchState");
        tSwitchState->setGeometry(QRect(240, 70, 91, 21));
        tSwitchState->setReadOnly(true);
        label = new QLabel(centralwidget);
        label->setObjectName("label");
        label->setGeometry(QRect(20, 20, 331, 41));
        label->setStyleSheet(QString::fromUtf8("font: 16pt \"Segoe UI\";\n"
"color: rgb(0, 0, 0)"));
        label->setLineWidth(2);
        tSwitchState_2 = new QLineEdit(centralwidget);
        tSwitchState_2->setObjectName("tSwitchState_2");
        tSwitchState_2->setGeometry(QRect(240, 130, 91, 21));
        tSwitchState_2->setReadOnly(true);
        tSwitch_2 = new QCheckBox(centralwidget);
        tSwitch_2->setObjectName("tSwitch_2");
        tSwitch_2->setGeometry(QRect(20, 120, 191, 41));
        tSwitch_2->setStyleSheet(QString::fromUtf8("QCheckBox {\n"
"    spacing: 5px;\n"
"\n"
"	font: 700 11pt \"Segoe UI\";\n"
"\n"
"	color: rgb(0, 0, 0);\n"
"}\n"
"\n"
"QCheckBox::indicator {\n"
"    width: 100px;\n"
"    height: 50 px;\n"
"}\n"
"\n"
"QCheckBox::indicator:unchecked{\n"
"	image: url(:/switchOff.png)\n"
"}\n"
"\n"
"QCheckBox::indicator:unchecked:hover{\n"
"	image: url(:/switchOffHovered.png)\n"
"}\n"
"\n"
"QCheckBox::indicator:checked{\n"
"	image: url(:/switchOn.png)\n"
"}\n"
"\n"
"QCheckBox::indicator:checked:hover{\n"
"	image: url(:/switchOnHovered.png)\n"
"}"));
        tSwitch_2->setIconSize(QSize(5, 5));
        tSwitch_2->setChecked(false);
        label_dog_gif = new QLabel(centralwidget);
        label_dog_gif->setObjectName("label_dog_gif");
        label_dog_gif->setGeometry(QRect(380, 30, 221, 211));
        label_dog_gif->setToolTipDuration(3);
        label_dog_gif->setFrameShape(QFrame::Panel);
        label_dog_gif->setScaledContents(true);
        tSwitch_3 = new QCheckBox(centralwidget);
        tSwitch_3->setObjectName("tSwitch_3");
        tSwitch_3->setGeometry(QRect(20, 190, 221, 41));
        tSwitch_3->setStyleSheet(QString::fromUtf8("QCheckBox {\n"
"    spacing: 5px;\n"
"\n"
"	font: 700 11pt \"Segoe UI\";\n"
"\n"
"	color: rgb(0, 0, 0);\n"
"}\n"
"\n"
"QCheckBox::indicator {\n"
"    width: 100px;\n"
"    height: 50 px;\n"
"}\n"
"\n"
"QCheckBox::indicator:unchecked{\n"
"	image: url(:/switchOff.png)\n"
"}\n"
"\n"
"QCheckBox::indicator:unchecked:hover{\n"
"	image: url(:/switchOffHovered.png)\n"
"}\n"
"\n"
"QCheckBox::indicator:checked{\n"
"	image: url(:/switchOn.png)\n"
"}\n"
"\n"
"QCheckBox::indicator:checked:hover{\n"
"	image: url(:/switchOnHovered.png)\n"
"}"));
        tSwitch_3->setIconSize(QSize(5, 5));
        tSwitch_3->setChecked(false);
        tSwitchState_3 = new QLineEdit(centralwidget);
        tSwitchState_3->setObjectName("tSwitchState_3");
        tSwitchState_3->setGeometry(QRect(240, 200, 91, 21));
        tSwitchState_3->setReadOnly(true);
        MainWindow->setCentralWidget(centralwidget);

        retranslateUi(MainWindow);

        QMetaObject::connectSlotsByName(MainWindow);
    } // setupUi

    void retranslateUi(QMainWindow *MainWindow)
    {
        MainWindow->setWindowTitle(QCoreApplication::translate("MainWindow", "CRITICAL Nuclear Science Research Software Development Demo", nullptr));
        tSwitch->setText(QCoreApplication::translate("MainWindow", "STJ Relay", nullptr));
        tSwitchState->setText(QCoreApplication::translate("MainWindow", "disabled", nullptr));
        label->setText(QCoreApplication::translate("MainWindow", "Toggle Switch Improvement Demo", nullptr));
        tSwitchState_2->setText(QCoreApplication::translate("MainWindow", "disabled", nullptr));
        tSwitch_2->setText(QCoreApplication::translate("MainWindow", "STJ Relay 2", nullptr));
        label_dog_gif->setText(QString());
        tSwitch_3->setText(QCoreApplication::translate("MainWindow", "DANCE MODE?", nullptr));
        tSwitchState_3->setText(QCoreApplication::translate("MainWindow", "deactivated", nullptr));
    } // retranslateUi

};

namespace Ui {
    class MainWindow: public Ui_MainWindow {};
} // namespace Ui

QT_END_NAMESPACE

#endif // UI_MAINWINDOW_H
