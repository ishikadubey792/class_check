import streamlit as st
from src.Screens.home_screen import home_screen
from src.Screens.teacher_screen import teacher_screen
from src.Screens.student_screen import student_screen

def main():
    home_screen()
    teacher_screen()
    student_screen()

main()    