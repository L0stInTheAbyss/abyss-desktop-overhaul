using System;
using System.Collections.Generic;
using System.Drawing;
using System.Drawing.Drawing2D;
using System.Drawing.Text;
using System.Runtime.InteropServices;
using System.Windows.Forms;

namespace AbyssSaver
{
    static class Program
    {
        [STAThread]
        static void Main(string[] args)
        {
            string mode = args.Length > 0 ? args[0].ToLowerInvariant() : "/s";
            if (mode.StartsWith("/p") || mode.StartsWith("/c")) return;
            Application.EnableVisualStyles();
            Application.Run(new SaverForm());
        }
    }

    class Petal { public float X, Y, VX, VY, Rot, VR, S, A, Ph; }

    class SaverForm : Form
    {
        Timer timer = new Timer();
        List<Petal> petals = new List<Petal>();
        Random rnd = new Random();
        Point lastMouse;
        bool armed = false;
        int startTicks = 0;
        float t = 0;
        float W, H, horizon;
        Font clockFont, dateFont, smallFont;
        [DllImport("user32.dll")] static extern bool SetCursorPos(int X, int Y);

        public SaverForm()
        {
            FormBorderStyle = FormBorderStyle.None;
            StartPosition = FormStartPosition.Manual;
            Bounds = Screen.PrimaryScreen.Bounds;
            TopMost = true;
            ShowInTaskbar = false;
            BackColor = Color.FromArgb(207, 231, 255);
            DoubleBuffered = true;
            SetStyle(ControlStyles.AllPaintingInWmPaint | ControlStyles.OptimizedDoubleBuffer | ControlStyles.UserPaint, true);
            try
            {
                string f = System.IO.Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData), @"Microsoft\Windows\Fonts\Steelar.otf");
                PrivateFontCollection pfc = new PrivateFontCollection();
                if (System.IO.File.Exists(f)) { pfc.AddFontFile(f); clockFont = new Font(pfc.Families[0], 150f, FontStyle.Regular, GraphicsUnit.Pixel); }
            }
            catch { }
            if (clockFont == null) clockFont = new Font("Segoe UI", 140f, FontStyle.Bold, GraphicsUnit.Pixel);
            dateFont = new Font("Yu Gothic UI", 34f, FontStyle.Regular, GraphicsUnit.Pixel);
            smallFont = new Font("Segoe UI", 22f, FontStyle.Regular, GraphicsUnit.Pixel);
            W = ClientSize.Width; H = ClientSize.Height; horizon = H * 0.64f;
            for (int i = 0; i < 34; i++) petals.Add(NewPetal(true));
            timer.Interval = 33; timer.Tick += OnTick; timer.Start();
            MouseMove += OnInput; MouseDown += OnInput; KeyDown += OnInput;
            Cursor.Hide(); lastMouse = Cursor.Position;
            Shown += delegate { Cursor.Hide(); startTicks = Environment.TickCount; timer.Start(); armed = true; };
            KeyPreview = true;
        }

        Petal NewPetal(bool any)
        {
            return new Petal { X = any ? (float)rnd.NextDouble() * W : -30, Y = any ? (float)rnd.NextDouble() * H : -20, VX = 22 + (float)rnd.NextDouble() * 45, VY = 10 + (float)rnd.NextDouble() * 24,
                Rot = (float)rnd.NextDouble() * 6.28f, VR = ((float)rnd.NextDouble() - 0.5f) * 2.4f, S = 0.7f + (float)rnd.NextDouble() * 1.3f, A = 0.25f + (float)rnd.NextDouble() * 0.5f, Ph = (float)rnd.NextDouble() * 6.28f };
        }

        bool CanClose() { return armed && Environment.TickCount - startTicks > 700; }
        void OnInput(object s, EventArgs e) { if (CanClose()) Close(); }
        void OnInput(object s, MouseEventArgs e) { if (CanClose()) Close(); }
        void OnInput(object s, KeyEventArgs e) { if (CanClose()) Close(); }

        void OnTick(object s, EventArgs e) { t += 0.033f; Invalidate(); }

        protected override void OnPaint(PaintEventArgs e)
        {
            Graphics g = e.Graphics; g.SmoothingMode = SmoothingMode.AntiAlias;
            RectangleF r = new RectangleF(0, 0, W, horizon);
            using (LinearGradientBrush sky = new LinearGradientBrush(r, Color.FromArgb(207, 231, 255), Color.FromArgb(255, 177, 208), 90f))
            {
                ColorBlend cb = new ColorBlend(4); cb.Colors = new[] { Color.FromArgb(207, 231, 255), Color.FromArgb(243, 230, 247), Color.FromArgb(255, 208, 226), Color.FromArgb(255, 177, 208) }; cb.Positions = new[] { 0f, 0.55f, 0.82f, 1f };
                sky.InterpolationColors = cb; g.FillRectangle(sky, 0, 0, W, horizon + 1);
            }
            Random rs = new Random(7);
            for (int i = 0; i < 150; i++)
            {
                float x = (float)rs.NextDouble() * W, y = (float)rs.NextDouble() * horizon * 0.8f, sz = 1 + (float)rs.NextDouble() * 2f;
                int tw = (int)(120 + 120 * Math.Sin(t * (0.8 + rs.NextDouble()) + i)); if (tw < 30) tw = 30; if (tw > 255) tw = 255;
                using (SolidBrush b = new SolidBrush(Color.FromArgb(tw, 230, 240, 255))) g.FillEllipse(b, x, y, sz, sz);
            }
            float cx = W / 2, cy = horizon - H * 0.17f, R = Math.Min(W, H) * 0.24f;
            using (GraphicsPath gp = new GraphicsPath())
            {
                gp.AddEllipse(cx - R, cy - R, R * 2, R * 2);
                using (LinearGradientBrush sun = new LinearGradientBrush(new RectangleF(cx - R, cy - R, R * 2, R * 2), Color.FromArgb(255, 214, 230), Color.FromArgb(255, 222, 186), 90f))
                { g.FillPath(sun, gp); }
                g.SetClip(gp);
                using (SolidBrush cut = new SolidBrush(Color.FromArgb(255, 198, 220)))
                {
                    float off = (t * 16f) % (R * 0.34f);
                    for (int i = 0; i < 9; i++) { float y = cy + R * 0.16f + i * R * 0.13f + off * 0.35f; g.FillRectangle(cut, cx - R, y, R * 2, 4 + i * 1.7f); }
                }
                g.ResetClip();
            }
            PointF[][] ridges = new[] {
                Ridge(horizon + 8, H * 0.16f, 1234), Ridge(horizon + 26, H * 0.105f, 4321) };
            using (SolidBrush b1 = new SolidBrush(Color.FromArgb(187, 221, 255))) g.FillPolygon(b1, ridges[0]);
            using (SolidBrush b2 = new SolidBrush(Color.FromArgb(205, 184, 240))) g.FillPolygon(b2, ridges[1]);
            using (LinearGradientBrush gg = new LinearGradientBrush(new PointF(0, horizon), new PointF(0, H), Color.FromArgb(255, 211, 228), Color.FromArgb(217, 196, 240)))
                g.FillRectangle(gg, 0, horizon, W, H - horizon);
            float vx = W / 2, vy = horizon + 4;
            using (Pen pc = new Pen(Color.FromArgb(170, 79, 163, 255), Math.Max(1.2f, H / 700f)))
                for (int i = -24; i <= 24; i++) g.DrawLine(pc, vx, vy, vx + i * W * 0.075f, H + 40);
            for (int k = 0; k < 26; k++)
            {
                float z = (k + (t * 1.15f) % 1f) / 26f; float p = (float)Math.Pow(z, 2.25); float y = vy + (H - vy) * p;
                int al = (int)(Math.Min(1f, 0.25f + p * 1.4f) * 200);
                using (Pen pp = new Pen(Color.FromArgb(al, 255, 120, 170), Math.Max(1.2f, H / 700f))) g.DrawLine(pp, 0, y, W, y);
            }
            using (Pen ph = new Pen(Color.FromArgb(235, 255, 240, 246), 2f)) g.DrawLine(ph, 0, horizon, W, horizon);
            foreach (Petal p in petals)
            {
                p.Ph += 0.06f; p.X += p.VX * 0.033f + (float)Math.Sin(p.Ph) * 0.8f; p.Y += p.VY * 0.033f + (float)Math.Cos(p.Ph * 0.7f) * 0.4f; p.Rot += p.VR * 0.033f;
                if (p.X > W + 30 || p.Y > H + 30) { Petal n = NewPetal(false); p.X = n.X; p.Y = n.Y; p.VX = n.VX; p.VY = n.VY; }
                GraphicsState st = g.Save(); g.TranslateTransform(p.X, p.Y); g.RotateTransform(p.Rot * 57.3f); g.ScaleTransform(p.S, p.S);
                using (SolidBrush b = new SolidBrush(Color.FromArgb((int)(p.A * 255), 255, 130, 178)))
                {
                    using (GraphicsPath pp = new GraphicsPath()) { pp.AddBezier(0, 0, 28, -22, 56, 0, 0, 22); pp.AddBezier(0, 22, -28, 9, -18, -9, 0, 0); g.FillPath(b, pp); }
                }
                g.Restore(st);
            }
            string time = DateTime.Now.ToString("HH:mm"); string date = DateTime.Now.ToString("dddd, d. MMMM yyyy", new System.Globalization.CultureInfo("de-DE"));
            StringFormat sf = new StringFormat { Alignment = StringAlignment.Center };
            using (SolidBrush shadow = new SolidBrush(Color.FromArgb(90, 255, 255, 255))) g.DrawString(time, clockFont, shadow, cx + 5, H * 0.13f + 5, sf);
            using (SolidBrush white = new SolidBrush(Color.FromArgb(240, 23, 51, 92))) g.DrawString(time, clockFont, white, cx, H * 0.13f, sf);
            using (SolidBrush cyBrush = new SolidBrush(Color.FromArgb(240, 79, 163, 255))) g.DrawString(date, dateFont, cyBrush, cx, H * 0.13f + clockFont.GetHeight(g) + 24, sf);
            using (SolidBrush pk = new SolidBrush(Color.FromArgb(190, 120, 70, 150))) g.DrawString("ABYSS'S DESKTOP OVERHAUL  ·  SAKURA GLASS", smallFont, pk, cx, H - 70, sf);
        }

        PointF[] Ridge(float baseY, float amp, int seed)
        {
            Random r = new Random(seed); List<PointF> pts = new List<PointF>(); pts.Add(new PointF(0, H));
            for (int i = 0; i <= 22; i++)
            {
                float x = W * i / 22f; float frac = Math.Abs(x - W / 2) / (W / 2);
                pts.Add(new PointF(x, baseY - amp * (0.35f + 0.65f * (float)r.NextDouble()) * (0.45f + 0.55f * frac)));
            }
            pts.Add(new PointF(W, H)); return pts.ToArray();
        }
    }
}
