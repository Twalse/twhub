using System.Windows;
namespace TwHub
{
    public partial class ExifWindow : Window
    {
        public ExifWindow()
        {
            InitializeComponent();
        }

        private void SelectFile_Click(object sender, RoutedEventArgs e)
        {
            System.Windows.MessageBox.Show("Чтение EXIF данных из файлов изображений будет добавлено в следующей версии.", "В разработке", MessageBoxButton.OK, MessageBoxImage.Information);
        }
    }
}
