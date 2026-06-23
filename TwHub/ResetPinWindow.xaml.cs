using System.Windows;

namespace TwHub
{
    public partial class ResetPinWindow : Window
    {
        public string CurrentPin { get; set; } = "";

        public ResetPinWindow()
        {
            InitializeComponent();
        }

        private void OkBtn_Click(object sender, RoutedEventArgs e)
        {
            if (PinInput.Password == CurrentPin)
            {
                DialogResult = true;
                Close();
            }
            else
            {
                System.Windows.MessageBox.Show("Неверный ПИН-код.", "Ошибка", System.Windows.MessageBoxButton.OK, System.Windows.MessageBoxImage.Error);
            }
        }
    }
}
