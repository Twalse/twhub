using System;
using System.Collections.Generic;
using System.IO;
using System.Windows;
using System.Windows.Controls;
using System.Windows.Input;
using System.Windows.Media;
using System.Windows.Threading;
using Newtonsoft.Json;
using OtpNet;

namespace TwHub
{
    public partial class TwAuthWindow : Window
    {
        private DispatcherTimer _timer;
        private Dictionary<string, string> _accounts = new Dictionary<string, string>();
        private string _dataPath = "twauth_data.json";
        private string _pinFile = "twauth_pin.txt";

        public string CurrentLanguage { get; private set; } = "EN";

        public TwAuthWindow()
        {
            InitializeComponent();

            this.Loaded += TwAuthWindow_Loaded;
            this.Closed += (s, e) => { if (_timer != null) _timer.Stop(); };

            _timer = new DispatcherTimer();
            _timer.Interval = TimeSpan.FromMilliseconds(100);
            _timer.Tick += Timer_Tick;
            _timer.Start();
        }

        private void TwAuthWindow_Loaded(object sender, RoutedEventArgs e)
        {
            if (!CheckPin())
            {
                this.Close();
                return;
            }

            LoadAccounts();
            RenderAccounts();
        }

        private bool CheckPin()
        {
            if (File.Exists(_pinFile))
            {
                string currentPin = File.ReadAllText(_pinFile);
                ResetPinWindow pinWin = new ResetPinWindow();
                pinWin.CurrentPin = currentPin;
                pinWin.Title = "Enter PIN";
                pinWin.Owner = this;
                if (pinWin.ShowDialog() != true)
                {
                    return false;
                }
            }
            return true;
        }

        public void UpdateLanguage(string lang)
        {
            CurrentLanguage = lang;
            if (lang == "RU")
            {
                TitleBlock.Text = "Аутентификатор";
            }
            else
            {
                TitleBlock.Text = "Authenticator";
            }
        }

        private void LoadAccounts()
        {
            if (File.Exists(_dataPath))
            {
                try
                {
                    string json = File.ReadAllText(_dataPath);
                    _accounts = JsonConvert.DeserializeObject<Dictionary<string, string>>(json) ?? new Dictionary<string, string>();
                }
                catch { }
            }
        }

        private void SaveAccounts()
        {
            try
            {
                string json = JsonConvert.SerializeObject(_accounts, Formatting.Indented);
                File.WriteAllText(_dataPath, json);
            }
            catch { }
        }

        private void Timer_Tick(object sender, EventArgs e)
        {
            long unixTimestamp = DateTimeOffset.UtcNow.ToUnixTimeSeconds();
            long remainder = unixTimestamp % 30;
            TimeProgressBar.Value = 30 - remainder;

            UpdateCodes();
        }

        private void RenderAccounts()
        {
            AccountsListPanel.Children.Clear();
            foreach (var kvp in _accounts)
            {
                Border border = new Border
                {
                    Background = new SolidColorBrush(System.Windows.Media.Color.FromRgb(30, 30, 30)),
                    CornerRadius = new CornerRadius(15),
                    Margin = new Thickness(0, 0, 0, 10),
                    Padding = new Thickness(15)
                };

                StackPanel stack = new StackPanel();

                Grid header = new Grid();
                header.ColumnDefinitions.Add(new ColumnDefinition { Width = new GridLength(1, GridUnitType.Star) });
                header.ColumnDefinitions.Add(new ColumnDefinition { Width = GridLength.Auto });

                TextBlock nameBlock = new TextBlock
                {
                    Text = kvp.Key,
                    Foreground = System.Windows.Media.Brushes.White,
                    FontSize = 14
                };
                Grid.SetColumn(nameBlock, 0);

                System.Windows.Controls.Button menuBtn = new System.Windows.Controls.Button
                {
                    Content = "⋮",
                    Width = 30,
                    Background = new SolidColorBrush(System.Windows.Media.Color.FromRgb(30, 30, 30)),
                    Foreground = System.Windows.Media.Brushes.White,
                    BorderThickness = new Thickness(0),
                    Tag = kvp.Key
                };
                menuBtn.Click += MenuBtn_Click;
                Grid.SetColumn(menuBtn, 1);

                header.Children.Add(nameBlock);
                header.Children.Add(menuBtn);

                TextBlock codeBlock = new TextBlock
                {
                    Text = "------",
                    Foreground = new SolidColorBrush((System.Windows.Media.Color)System.Windows.Media.ColorConverter.ConvertFromString("#5865F2")),
                    FontSize = 36,
                    FontWeight = FontWeights.Bold,
                    Margin = new Thickness(0, 10, 0, 0),
                    Tag = kvp.Key
                };

                stack.Children.Add(header);
                stack.Children.Add(codeBlock);
                border.Child = stack;

                border.MouseLeftButtonUp += (s, e) => CopyCode(kvp.Key);

                AccountsListPanel.Children.Add(border);
            }
            UpdateCodes();
        }

        private void UpdateCodes()
        {
            foreach (Border border in AccountsListPanel.Children)
            {
                if (border.Child is StackPanel stack && stack.Children.Count > 1 && stack.Children[1] is TextBlock codeBlock)
                {
                    string accountName = codeBlock.Tag.ToString() ?? "";
                    if (_accounts.TryGetValue(accountName, out string secret))
                    {
                        try
                        {
                            var base32Bytes = Base32Encoding.ToBytes(secret);
                            var totp = new Totp(base32Bytes);
                            string code = totp.ComputeTotp();
                            codeBlock.Text = $"{code.Substring(0, 3)} {code.Substring(3, 3)}";
                        }
                        catch
                        {
                            codeBlock.Text = "ERR";
                        }
                    }
                }
            }
        }

        private void CopyCode(string accountName)
        {
            if (_accounts.TryGetValue(accountName, out string secret))
            {
                try
                {
                    var base32Bytes = Base32Encoding.ToBytes(secret);
                    var totp = new Totp(base32Bytes);
                    string code = totp.ComputeTotp();
                    System.Windows.Clipboard.SetText(code);
                    System.Windows.MessageBox.Show(CurrentLanguage == "RU" ? "Скопировано!" : "Copied!");
                }
                catch { }
            }
        }

        private void MenuBtn_Click(object sender, RoutedEventArgs e)
        {
            if (sender is System.Windows.Controls.Button btn && btn.Tag != null)
            {
                string accountName = btn.Tag.ToString() ?? "";
                string title = CurrentLanguage == "RU" ? "Удалить аккаунт" : "Delete account";
                string msg = CurrentLanguage == "RU" ? $"Удалить аккаунт {accountName}?" : $"Delete account {accountName}?";

                var result = System.Windows.MessageBox.Show(msg, title, System.Windows.MessageBoxButton.YesNo, System.Windows.MessageBoxImage.Question);
                if (result == System.Windows.MessageBoxResult.Yes)
                {
                    _accounts.Remove(accountName);
                    SaveAccounts();
                    RenderAccounts();
                }
            }
        }

        private void AddAccount_Click(object sender, RoutedEventArgs e)
        {
            var addWindow = new AddAccountWindow();
            addWindow.Owner = this;
            if (addWindow.ShowDialog() == true)
            {
                _accounts[addWindow.AccountName] = addWindow.AccountSecret;
                SaveAccounts();
                RenderAccounts();
            }
        }

        private void Settings_Click(object sender, RoutedEventArgs e)
        {
            var settingsWin = new TwAuthSettingsWindow(this);
            settingsWin.Owner = this;
            settingsWin.ShowDialog();
            if (settingsWin.ErasedCodes)
            {
                _accounts.Clear();
                SaveAccounts();
                RenderAccounts();
            }
        }
    }
}
