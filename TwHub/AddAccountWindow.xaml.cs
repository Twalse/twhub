using System.Windows;

namespace TwHub
{
    public partial class AddAccountWindow : Window
    {
        public string AccountName { get; private set; } = "";
        public string AccountSecret { get; private set; } = "";

        public AddAccountWindow()
        {
            InitializeComponent();
        }

        private void AddBtn_Click(object sender, RoutedEventArgs e)
        {
            if (!string.IsNullOrWhiteSpace(NameInput.Text) && !string.IsNullOrWhiteSpace(SecretInput.Text))
            {
                AccountName = NameInput.Text.Trim();
                AccountSecret = SecretInput.Text.Trim().Replace(" ", "");
                DialogResult = true;
                Close();
            }
        }
    }
}
