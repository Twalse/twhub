using System;
using System.Windows;
using System.Windows.Threading;

namespace TwHub
{
    public partial class ClockWindow : Window
    {
        private DispatcherTimer _timer;

        public ClockWindow()
        {
            InitializeComponent();
            _timer = new DispatcherTimer();
            _timer.Interval = TimeSpan.FromSeconds(1);
            _timer.Tick += (s, e) => { TimeText.Text = DateTime.Now.ToString("HH:mm:ss"); };
            _timer.Start();

            this.Closed += (s, e) => _timer.Stop();
        }
    }
}
