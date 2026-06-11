from kivy.app import App
from kivy.uix.image import Image
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button

class QuranApp(App):
    def build(self):
        self.page = 1

        layout = BoxLayout(orientation='vertical')
        self.img = Image(source=f'pages/{self.page}.png')

        btns = BoxLayout(size_hint=(1, 0.1))

        prev_btn = Button(text="السابق")
        next_btn = Button(text="التالي")

        prev_btn.bind(on_press=self.prev_page)
        next_btn.bind(on_press=self.next_page)

        btns.add_widget(prev_btn)
        btns.add_widget(next_btn)

        layout.add_widget(self.img)
        layout.add_widget(btns)

        return layout

    def next_page(self, instance):
        if self.page < 604:
            self.page += 1
            self.img.source = f'pages/{self.page}.png'

    def prev_page(self, instance):
        if self.page > 1:
            self.page -= 1
            self.img.source = f'pages/{self.page}.png'

QuranApp().run()