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


bool state1, state2, state3;

void MainWindow::on_tSwitch_stateChanged(int arg1)
{

    state1 = ui->tSwitch->checkState();
    if(state1 == true){
        ui->tSwitchState->setText("enabled");
    }else{
        ui->tSwitchState->setText("disabled");
    }

}

void MainWindow::on_tSwitch_2_stateChanged(int arg1)
{
    state2 = ui->tSwitch_2->checkState();
    if(state2 == true){
        ui->tSwitchState_2->setText("enabled");
    }else{
        ui->tSwitchState_2->setText("disabled");
    }

}


void MainWindow::on_tSwitch_3_stateChanged(int arg1)
{
    //load the gif
    QMovie *dogGif = new QMovie(":/DancingDog.gif"); //set the gif path

    //set the label as the gif
    ui->label_dog_gif->setMovie(dogGif);
    ui->label_dog_gif->setVisible(true);
    ui->label_dog_gif->raise();

    state3 = ui->tSwitch_3->checkState();
    if(state3 == true){
        ui->tSwitchState_3->setText("ACTIVATED   XD");
        dogGif->start();

    }else{
        ui->tSwitchState_3->setText("deactivated :(");
        dogGif->stop();
    }

    // check if the path is bad. This should actually be done first but here it sets the label
    if(!dogGif->isValid()){
        ui->tSwitchState_3->setText("bad path");
    }

}

