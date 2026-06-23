using System.Diagnostics;
using System.Windows;
using System.Windows.Controls;
using System.Windows.Media;
using System.IO;

namespace TwHub
{
    public partial class TwAuthSettingsWindow : Window
    {
        public bool ErasedCodes { get; private set; } = false;
        private TwAuthWindow _parent;
        private string _pinFile = "twauth_pin.txt";

        public TwAuthSettingsWindow(TwAuthWindow parent)
        {
            InitializeComponent();
            _parent = parent;

            // Set initial combo values to match parent
            if (_parent.CurrentLanguage == "RU") LanguageCombo.SelectedIndex = 0;
            else LanguageCombo.SelectedIndex = 1;
        }

        private void CloseBtn_Click(object sender, RoutedEventArgs e)
        {
            Close();
        }

        private void ShareBtn_Click(object sender, RoutedEventArgs e)
        {
            Process.Start(new ProcessStartInfo
            {
                FileName = "https://github.com/Twalse",
                UseShellExecute = true
            });
        }

        private void EraseCodesBtn_Click(object sender, RoutedEventArgs e)
        {
            var res = System.Windows.MessageBox.Show("Вы уверены, что хотите стереть все коды?", "Подтверждение", System.Windows.MessageBoxButton.YesNo, System.Windows.MessageBoxImage.Warning);
            if (res == System.Windows.MessageBoxResult.Yes)
            {
                ErasedCodes = true;
                System.Windows.MessageBox.Show("Коды стерты.");
            }
        }

        private void SetPinBtn_Click(object sender, RoutedEventArgs e)
        {
            SetPinWindow win = new SetPinWindow();
            win.Owner = this;
            if (win.ShowDialog() == true)
            {
                File.WriteAllText(_pinFile, win.PinCode);
                System.Windows.MessageBox.Show("ПИН-код установлен.");
            }
        }

        private void ResetPinBtn_Click(object sender, RoutedEventArgs e)
        {
            if (File.Exists(_pinFile))
            {
                string currentPin = File.ReadAllText(_pinFile);
                ResetPinWindow win = new ResetPinWindow();
                win.CurrentPin = currentPin;
                win.Owner = this;
                if (win.ShowDialog() == true)
                {
                    File.Delete(_pinFile);
                    ErasedCodes = true; // Erase codes when PIN is reset
                    System.Windows.MessageBox.Show("ПИН-код сброшен, все коды безопасности стерты.");
                }
            }
            else
            {
                System.Windows.MessageBox.Show("ПИН-код не установлен.");
            }
        }

        private void ThemeCombo_SelectionChanged(object sender, SelectionChangedEventArgs e)
        {
            if (ThemeCombo?.SelectedItem is ComboBoxItem item && _parent != null)
            {
                string theme = item.Tag.ToString() ?? "dark";
                if (theme == "dark")
                    _parent.Background = new SolidColorBrush((System.Windows.Media.Color)System.Windows.Media.ColorConverter.ConvertFromString("#121212"));
                else if (theme == "light")
                    _parent.Background = new SolidColorBrush((System.Windows.Media.Color)System.Windows.Media.ColorConverter.ConvertFromString("#F2F3F5"));
                else if (theme == "green")
                    _parent.Background = new SolidColorBrush((System.Windows.Media.Color)System.Windows.Media.ColorConverter.ConvertFromString("#0f291e"));
                else if (theme == "purple")
                    _parent.Background = new SolidColorBrush((System.Windows.Media.Color)System.Windows.Media.ColorConverter.ConvertFromString("#2b1136"));
            }
        }

        private void LanguageCombo_SelectionChanged(object sender, SelectionChangedEventArgs e)
        {
            if (LanguageCombo?.SelectedItem is ComboBoxItem item && _parent != null)
            {
                string lang = item.Tag.ToString() ?? "EN";
                _parent.UpdateLanguage(lang);
            }
        }
    }
}
