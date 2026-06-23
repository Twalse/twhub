using System.Windows;

namespace TwHub
{
    public partial class SetPinWindow : Window
    {
        public string PinCode { get; private set; } = "";

        public SetPinWindow()
        {
            InitializeComponent();
        }

        private void OkBtn_Click(object sender, RoutedEventArgs e)
        {
            if (Pin1Input.Password == Pin2Input.Password && !string.IsNullOrWhiteSpace(Pin1Input.Password))
            {
                PinCode = Pin1Input.Password;
                DialogResult = true;
                Close();
            }
            else
            {
                System.Windows.MessageBox.Show("ПИН-коды не совпадают или пусты.", "Ошибка", System.Windows.MessageBoxButton.OK, System.Windows.MessageBoxImage.Error);
            }
        }
    }
}
