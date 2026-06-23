using System;
using System.Diagnostics;
using System.Windows;
using System.Windows.Controls;
using System.Windows.Input;
using System.Windows.Media;

namespace TwHub
{
    public partial class MainWindow : Window
    {
        private string _currentLang = "RU";
        private string _selectedApp = "";

        public MainWindow()
        {
            InitializeComponent();
            ApplyTheme("Dark");
        }

        private void Window_MouseDown(object sender, MouseButtonEventArgs e)
        {
            if (e.ChangedButton == MouseButton.Left)
                this.DragMove();
        }

        private void CloseBtn_Click(object sender, RoutedEventArgs e)
        {
            System.Windows.Application.Current.Shutdown();
        }

        private void MinimizeBtn_Click(object sender, RoutedEventArgs e)
        {
            this.WindowState = WindowState.Minimized;
        }

        private void SettingsBtn_Click(object sender, RoutedEventArgs e)
        {
            SettingsPanel.Visibility = Visibility.Visible;
            ProgramInfoPanel.Visibility = Visibility.Collapsed;
            WelcomePanel.Visibility = Visibility.Collapsed;
        }

        private void SettingsCloseBtn_Click(object sender, RoutedEventArgs e)
        {
            SettingsPanel.Visibility = Visibility.Collapsed;
            if (!string.IsNullOrEmpty(_selectedApp))
                ProgramInfoPanel.Visibility = Visibility.Visible;
            else
                WelcomePanel.Visibility = Visibility.Visible;
        }

        private void AppSelect_Click(object sender, RoutedEventArgs e)
        {
            if (sender is System.Windows.Controls.Button btn && btn.Tag != null)
            {
                // Reset borders
                App1Btn.BorderBrush = System.Windows.Media.Brushes.Transparent;
                App2Btn.BorderBrush = System.Windows.Media.Brushes.Transparent;
                App3Btn.BorderBrush = System.Windows.Media.Brushes.Transparent;
                App4Btn.BorderBrush = System.Windows.Media.Brushes.Transparent;
                App5Btn.BorderBrush = System.Windows.Media.Brushes.Transparent;

                // Highlight selected
                btn.BorderBrush = new SolidColorBrush((System.Windows.Media.Color)System.Windows.Media.ColorConverter.ConvertFromString("#5865F2"));
                _selectedApp = btn.Tag?.ToString() ?? "";

                UpdateProgramInfo();

                SettingsPanel.Visibility = Visibility.Collapsed;
                WelcomePanel.Visibility = Visibility.Collapsed;
                ProgramInfoPanel.Visibility = Visibility.Visible;
            }
        }

        private void UpdateProgramInfo()
        {
            if (_selectedApp == "TwAuth")
            {
                SelectedProgramIcon.Text = "🔐";
                ProgramTitle.Text = "TwAuth";
                ProgramDescription.Text = _currentLang == "RU"
                    ? "Программа для получения кодов восстановления для аккаунтов по 2FA."
                    : "A program to retrieve 2FA recovery codes for your accounts.";
                LaunchBtn.Content = _currentLang == "RU" ? "ЗАПУСТИТЬ" : "LAUNCH";
            }
            else if (_selectedApp == "TwZapret")
            {
                SelectedProgramIcon.Text = "🛡️";
                ProgramTitle.Text = "TwZapret";
                ProgramDescription.Text = _currentLang == "RU"
                    ? "Программа для обхода блокировок со стороны Роскомнадзора."
                    : "A program to bypass blocks by Roskomnadzor.";
                LaunchBtn.Content = _currentLang == "RU" ? "ЗАПУСТИТЬ" : "LAUNCH";
            }
            else if (_selectedApp == "Exif")
            {
                SelectedProgramIcon.Text = "📷";
                ProgramTitle.Text = "EXIFANALIZATOR";
                ProgramDescription.Text = _currentLang == "RU"
                    ? "Утилита для чтения метаданных и EXIF из изображений."
                    : "Utility to read metadata and EXIF data from images.";
                LaunchBtn.Content = _currentLang == "RU" ? "ЗАПУСТИТЬ" : "LAUNCH";
            }
            else if (_selectedApp == "Clock")
            {
                SelectedProgramIcon.Text = "⏰";
                ProgramTitle.Text = "TwClock";
                ProgramDescription.Text = _currentLang == "RU"
                    ? "Простые часы с таймером и секундомером."
                    : "Simple clock with a timer and stopwatch.";
                LaunchBtn.Content = _currentLang == "RU" ? "ЗАПУСТИТЬ" : "LAUNCH";
            }
            else if (_selectedApp == "TwClick")
            {
                SelectedProgramIcon.Text = "🖱️";
                ProgramTitle.Text = "TwClick";
                ProgramDescription.Text = _currentLang == "RU"
                    ? "Автокликер для автоматизации нажатий мыши."
                    : "Auto-clicker for mouse click automation.";
                LaunchBtn.Content = _currentLang == "RU" ? "ЗАПУСТИТЬ" : "LAUNCH";
            }
        }

        private void LaunchBtn_Click(object sender, RoutedEventArgs e)
        {
            if (_selectedApp == "TwZapret")
            {
                TwZapretWindow twZapretWindow = new TwZapretWindow();
                twZapretWindow.Show();
            }
            else if (_selectedApp == "TwAuth")
            {
                TwAuthWindow twAuthWindow = new TwAuthWindow();
                twAuthWindow.Show();
            }
            else if (_selectedApp == "Exif")
            {
                ExifWindow exifWin = new ExifWindow();
                exifWin.Show();
            }
            else if (_selectedApp == "Clock")
            {
                ClockWindow clockWin = new ClockWindow();
                clockWin.Show();
            }
            else if (_selectedApp == "TwClick")
            {
                TwClickWindow clickWin = new TwClickWindow();
                clickWin.Show();
            }
        }

        private void LanguageCombo_SelectionChanged(object sender, SelectionChangedEventArgs e)
        {
            if (LanguageCombo?.SelectedItem is ComboBoxItem item && item.Tag != null)
            {
                _currentLang = item.Tag?.ToString() ?? "RU";
                UpdateTranslations();
            }
        }

        private void ThemeCombo_SelectionChanged(object sender, SelectionChangedEventArgs e)
        {
            if (ThemeCombo?.SelectedItem is ComboBoxItem item && item.Tag != null)
            {
                ApplyTheme(item.Tag?.ToString() ?? "Dark");
            }
        }

        private void UpdateTranslations()
        {
            if (_currentLang == "RU")
            {
                SettingsTitle.Text = "Настройки";
                LanguageLabel.Text = "Язык (Language):";
                ThemeLabel.Text = "Тема оформления:";
                SettingsCloseBtn.Content = "ЗАКРЫТЬ";
            }
            else
            {
                SettingsTitle.Text = "Settings";
                LanguageLabel.Text = "Language (Язык):";
                ThemeLabel.Text = "Theme:";
                SettingsCloseBtn.Content = "CLOSE";
            }

            if (!string.IsNullOrEmpty(_selectedApp))
                UpdateProgramInfo();
        }

        private void ApplyTheme(string theme)
        {
            if (theme == "Dark")
            {
                Resources["WindowBackgroundBrush"] = new SolidColorBrush((System.Windows.Media.Color)System.Windows.Media.ColorConverter.ConvertFromString("#18191C"));
            }
            else if (theme == "Light")
            {
                Resources["WindowBackgroundBrush"] = new SolidColorBrush((System.Windows.Media.Color)System.Windows.Media.ColorConverter.ConvertFromString("#F2F3F5"));
            }
            else if (theme == "Purple")
            {
                Resources["WindowBackgroundBrush"] = new SolidColorBrush((System.Windows.Media.Color)System.Windows.Media.ColorConverter.ConvertFromString("#2b1136"));
            }
            else if (theme == "DarkGreen")
            {
                Resources["WindowBackgroundBrush"] = new SolidColorBrush((System.Windows.Media.Color)System.Windows.Media.ColorConverter.ConvertFromString("#0f291e"));
            }
            else if (theme == "DarkBlue")
            {
                Resources["WindowBackgroundBrush"] = new SolidColorBrush((System.Windows.Media.Color)System.Windows.Media.ColorConverter.ConvertFromString("#0d1b2a"));
            }
        }
    }
}
