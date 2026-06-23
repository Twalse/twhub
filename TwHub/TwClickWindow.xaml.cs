using System.Windows;
namespace TwHub
{
    public partial class TwClickWindow : Window
    {
        public TwClickWindow()
        {
            InitializeComponent();
        }

        private void StartBtn_Click(object sender, RoutedEventArgs e)
        {
            System.Windows.MessageBox.Show("Логика автокликера (иммитация мыши) будет реализована.", "В разработке", MessageBoxButton.OK, MessageBoxImage.Information);
        }
    }
}
