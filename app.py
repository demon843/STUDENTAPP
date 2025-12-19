import wx
import requests
import feedparser


# ================= MAIN FRAME =================
class MainFrame(wx.Frame):
    def __init__(self):
        super().__init__(None, title="Student Assistant", size=(1000, 650))
        self.SetBackgroundColour(wx.Colour(45, 45, 45))

        root = wx.Panel(self)
        root.SetBackgroundColour(wx.Colour(45, 45, 45))
        main_sizer = wx.BoxSizer(wx.HORIZONTAL)

        # ---------------- SIDEBAR ----------------
        sidebar = wx.Panel(root, size=(220, -1))
        sidebar.SetBackgroundColour(wx.Colour(30, 30, 30))
        sidebar_sizer = wx.BoxSizer(wx.VERTICAL)

        title = wx.StaticText(sidebar, label="Student\nAssistant")
        title.SetFont(wx.Font(18, wx.FONTFAMILY_DEFAULT, wx.FONTSTYLE_NORMAL, wx.FONTWEIGHT_BOLD))
        title.SetForegroundColour(wx.WHITE)

        sidebar_sizer.Add(title, 0, wx.ALIGN_CENTER | wx.TOP, 20)
        sidebar_sizer.AddSpacer(30)

        buttons = {}
        for name in ["Dashboard", "Weather", "News", "Currency", "Chatbot"]:
            btn = wx.Button(sidebar, label=name)
            buttons[name.lower()] = btn
            sidebar_sizer.Add(btn, 0, wx.EXPAND | wx.ALL, 8)

        sidebar_sizer.AddStretchSpacer()
        sidebar.SetSizer(sidebar_sizer)

        # ---------------- CONTENT ----------------
        self.content = wx.Panel(root)
        self.content.SetBackgroundColour(wx.Colour(60, 60, 60))
        self.content_sizer = wx.BoxSizer(wx.VERTICAL)
        self.content.SetSizer(self.content_sizer)

        self.views = {
            "dashboard": self.make_dashboard_view(),
            "weather": self.make_weather_view(),
            "news": self.make_news_view(),
            "currency": self.make_currency_view(),
            "chatbot": self.make_chatbot_view()
        }

        for v in self.views.values():
            v.Hide()
            self.content_sizer.Add(v, 1, wx.EXPAND)

        self.show_view("dashboard")

        for k, btn in buttons.items():
            btn.Bind(wx.EVT_BUTTON, lambda e, name=k: self.show_view(name))

        main_sizer.Add(sidebar, 0, wx.EXPAND)
        main_sizer.Add(self.content, 1, wx.EXPAND)
        root.SetSizer(main_sizer)
        self.Show()

    # ================= DASHBOARD =================
    def make_dashboard_view(self):
        panel = wx.Panel(self.content)
        panel.SetBackgroundColour(wx.Colour(60, 60, 60))
        label = wx.StaticText(panel, label="Welcome to Student Assistant")
        label.SetFont(wx.Font(24, wx.FONTFAMILY_DEFAULT, wx.FONTSTYLE_NORMAL, wx.FONTWEIGHT_BOLD))
        label.SetForegroundColour(wx.WHITE)

        s = wx.BoxSizer(wx.VERTICAL)
        s.AddStretchSpacer()
        s.Add(label, 0, wx.ALIGN_CENTER)
        s.AddStretchSpacer()
        panel.SetSizer(s)
        return panel

    # ================= WEATHER =================
    def make_weather_view(self):
        panel = wx.Panel(self.content)
        panel.SetBackgroundColour(wx.Colour(60, 60, 60))

        city = wx.TextCtrl(panel, value="Bangalore", size=(220, -1))
        btn = wx.Button(panel, label="Get Weather")
        result = wx.StaticText(panel, label="")
        result.SetForegroundColour(wx.WHITE)

        def fetch(e):
            try:
                url = (
                    "https://api.openweathermap.org/data/2.5/weather"
                    f"?q={city.GetValue()}&appid=6d07954e1afe39ebc049a4ba397b1cac&units=metric"
                )
                d = requests.get(url, timeout=5).json()
                result.SetLabel(f"{d['main']['temp']}°C\n{d['weather'][0]['description'].title()}")
            except:
                result.SetLabel("Error fetching weather")

        btn.Bind(wx.EVT_BUTTON, fetch)

        s = wx.BoxSizer(wx.VERTICAL)
        s.AddStretchSpacer()
        s.Add(city, 0, wx.ALIGN_CENTER)
        s.Add(btn, 0, wx.ALIGN_CENTER | wx.TOP, 10)
        s.Add(result, 0, wx.ALIGN_CENTER | wx.TOP, 20)
        s.AddStretchSpacer()
        panel.SetSizer(s)
        return panel

    # ================= NEWS (STABLE RSS) =================
    def make_news_view(self):
        panel = wx.Panel(self.content)
        panel.SetBackgroundColour(wx.Colour(60, 60, 60))

        text = wx.TextCtrl(panel, style=wx.TE_MULTILINE | wx.TE_READONLY)
        feed = feedparser.parse("https://news.google.com/rss")

        if not feed.entries:
            text.SetValue("No news available. Check internet.")
        else:
            for e in feed.entries[:30]:
                text.AppendText(f"• {e.title}\n\n")

        s = wx.BoxSizer(wx.VERTICAL)
        s.Add(text, 1, wx.EXPAND | wx.ALL, 10)
        panel.SetSizer(s)
        return panel

    # ================= CURRENCY (YOUR LOGIC) =================
    def make_currency_view(self):
        panel = wx.Panel(self.content)
        panel.SetBackgroundColour(wx.Colour(60, 60, 60))

        amount = wx.TextCtrl(panel, value="1.0")
        from_c = wx.TextCtrl(panel, value="INR")
        to_c = wx.TextCtrl(panel, value="USD")
        btn = wx.Button(panel, label="Convert")
        result = wx.StaticText(panel, label="")
        result.SetForegroundColour(wx.WHITE)

        def convert(e):
            try:
                amt = float(amount.GetValue())
                fc = from_c.GetValue().upper()
                tc = to_c.GetValue().upper()

                url = f"https://api.exchangerate-api.com/v4/latest/{fc}"
                data = requests.get(url, timeout=10).json()

                rate = data["rates"][tc]
                converted = amt * rate

                result.SetLabel(
                    f"Amount: {amt} {fc}\n"
                    f"Converted: {converted:.2f} {tc}\n"
                    f"Rate: 1 {fc} = {rate:.4f} {tc}\n"
                    f"Date: {data['date']}"
                )
            except KeyError:
                result.SetLabel("Invalid currency code")
            except Exception as ex:
                result.SetLabel(str(ex))

        btn.Bind(wx.EVT_BUTTON, convert)

        s = wx.BoxSizer(wx.VERTICAL)
        s.AddStretchSpacer()
        for w in [amount, from_c, to_c, btn, result]:
            s.Add(w, 0, wx.ALIGN_CENTER | wx.TOP, 10)
        s.AddStretchSpacer()
        panel.SetSizer(s)
        return panel

    # ================= CHATBOT =================
    def make_chatbot_view(self):
        panel = wx.Panel(self.content)
        panel.SetBackgroundColour(wx.Colour(60, 60, 60))

        chat = wx.TextCtrl(panel, style=wx.TE_MULTILINE | wx.TE_READONLY)
        inp = wx.TextCtrl(panel)
        btn = wx.Button(panel, label="Send")

        def reply(e):
            msg = inp.GetValue().lower()
            if "study" in msg:
                chat.AppendText("Bot: Stay consistent. 2 hrs daily beats 10 hrs once.\n")
            elif "motivate" in msg:
                chat.AppendText("Bot: You didn’t come this far to quit.\n")
            else:
                chat.AppendText("Bot: I’m here to help!\n")
            inp.SetValue("")

        btn.Bind(wx.EVT_BUTTON, reply)

        s = wx.BoxSizer(wx.VERTICAL)
        s.Add(chat, 1, wx.EXPAND | wx.ALL, 10)
        s.Add(inp, 0, wx.EXPAND | wx.LEFT | wx.RIGHT, 10)
        s.Add(btn, 0, wx.ALIGN_RIGHT | wx.ALL, 10)
        panel.SetSizer(s)
        return panel

    def show_view(self, name):
        for v in self.views.values():
            v.Hide()
        self.views[name].Show()
        self.content.Layout()


# ================= APP =================
class MainApp(wx.App):
    def OnInit(self):
        MainFrame()
        return True


if __name__ == "__main__":
    app = MainApp()
    app.MainLoop()





