#android shape
if 1:
    from kivy.config import Config
    # Definir a janela como portrait
    Config.set('graphics', 'width', '360')   # largura típica de smartphone
    Config.set('graphics', 'height', '640')  # altura típica
    Config.set('graphics', 'resizable', '0') # opcional: impede redimensionar

from kivy.uix.boxlayout import BoxLayout
from kivy.uix.scrollview import ScrollView
from kivy.uix.gridlayout import GridLayout
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.screenmanager import ScreenManager, Screen, SlideTransition
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.uix.widget import Widget
from kivy.core.text import Label as CoreLabel
from kivy.animation import Animation
from kivy.metrics import dp
from kivy.utils import platform
from kivy.graphics import Color, Line
from kivy.uix.behaviors import ToggleButtonBehavior
from kivy.effects.scroll import ScrollEffect
from kivy.uix.recycleview import RecycleView
from kivy.uix.recycleboxlayout import RecycleBoxLayout
from kivy.core.clipboard import Clipboard

from pathlib import Path
import pickle as pkl
import os
import time

from kivymd.app import MDApp
from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.label import MDLabel
from kivymd.uix.button import MDIconButton
from kivymd.uix.textfield import MDTextField
from kivymd.uix.button import MDFloatingActionButton
from kivymd.uix.selectioncontrol import MDCheckbox
from kivymd.uix.button import MDRaisedButton
from kivymd.uix.anchorlayout import MDAnchorLayout
from kivy.graphics import Color, Rectangle, RoundedRectangle


if platform == "android":
    from android.storage import app_storage_path
    DATA_PATH = Path(app_storage_path()) / "data.pkl"
else:
    DATA_PATH = Path("data.pkl")

TEMP_PATH = DATA_PATH.with_suffix(".tmp")

def get_text_width(text, font_size):
    label = CoreLabel(text=text, font_size=font_size)
    label.refresh()
    return label.texture.size[0]

# Constantes globais




#Classes
if 1:
    class Grafo:
        def __init__(self):
            self.grafo = {}
            self.nodes = set()
            self.connections = {} # {n1:{n2,n3}

        def edge(self, n1, n2, val):
            self.grafo[(n1,n2)] = val
            self.nodes.update([n1,n2])


            if self.connections.get(n1, None) != None:
                self.connections[n1].update({n2:1})
            else:
                self.connections[n1] = {n2:1}

            if self.connections.get(n2, None) != None:
                self.connections[n2].update({n1:-1})
            else:
                self.connections[n2] = {n1:-1}

        def set_val(self, n1, n2, val):
            if self.grafo.get((n1,n2), None) != None:
                self.grafo[(n1,n2)] += val
            elif self.grafo.get((n2,n1), None) != None:
                self.grafo[(n2,n1)] -= val
            else:
                raise ValueError('Edge doesnt exist!')
    class Conta:
        def __init__(self):
            self.recibos = {}

        def adicionar(self, recibo):
            quem_pagou = recibo.quem_pagou
            if self.recibos.get(quem_pagou, None) != None:
                self.recibos[quem_pagou] += [recibo]
            else:
                self.recibos[quem_pagou] = [recibo]
        def pessoas(self):
            pessoas = set()
            for quem_pagou in self.recibos:
                pessoas.add(quem_pagou)
                for recibo in self.recibos[quem_pagou]:
                    for involvidos in recibo.recibo.keys():
                        if isinstance(involvidos,Grupo):
                            pessoas.update(involvidos.pessoas)
                        else:
                            pessoas.add(involvidos)

            return pessoas
        def transacoes(self, pessoas):
            pessoas = list(pessoas)
            transacoes = Grafo()
            for i in range(len(pessoas)):
                for j in range(i,len(pessoas)):
                    transacoes.edge(pessoas[i],pessoas[j],0)
            return transacoes
        def debts(self):
            pessoas = self.pessoas()
            transacoes = self.transacoes(pessoas)

            for quem_pagou in self.recibos:
                for recibo in self.recibos[quem_pagou]:
                    for involvidos_, transacao in recibo.recibo.items():

                        try:
                            valor = sum([valor for nome,valor in transacao])
                        except:
                            raise ValueError('Error: Invalid price')
                        #Grupo
                        if isinstance(involvidos_, Grupo):
                            involvidos = involvidos_.pessoas
                            for involvido in involvidos:
                                transacoes.set_val(quem_pagou, involvido, valor/len(involvidos))
                        #Singular
                        else:
                            involvido = involvidos_
                            transacoes.set_val(quem_pagou, involvido, valor)

            for pessoa in pessoas:
                transacoes.grafo.pop((pessoa,pessoa))

            self.dividas = []
            for transacao, valor in transacoes.grafo.items():
                if valor < 0:
                    transacaox = transacao[0]
                    transacaoy = transacao[1]
                    valor = -valor
                else:
                    transacaox = transacao[1]
                    transacaoy = transacao[0]
                if round(valor, 2) != 0:
                    self.dividas.append((transacaox, transacaoy, round(valor,2)))
            return self.dividas
        def recibos_str(self):
            self.recibos_txt = 'Receipts\n'
            self.recibos_dic = {}
            for quem_pagou in self.recibos:
                self.recibos_dic[quem_pagou] = []
                self.recibos_txt += f'{quem_pagou} payed:\n'
                for recibo in self.recibos[quem_pagou]:
                    self.recibos_dic[quem_pagou].append(str(recibo))
                    self.recibos_txt += f'{recibo}'
            return self.recibos_dic, self.recibos

        def net_debit(self):
            pessoas = self.pessoas()
            self.net_debit = {pessoa:0 for pessoa in pessoas}

            for quem_pagou in self.recibos:
                for recibo in self.recibos[quem_pagou]:
                    for involvidos_, transacao in recibo.recibo.items():
                        try:
                            valor = sum([valor for nome, valor in transacao])
                        except:
                            raise ValueError('Error: Invalid price')
                        # Grupo
                        if isinstance(involvidos_, Grupo):
                            involvidos = involvidos_.pessoas
                            for involvido in involvidos:
                                self.net_debit[involvido] += valor / len(involvidos)
                        # Singular
                        else:
                            involvido = involvidos_
                            self.net_debit[involvido] += valor
            return self.net_debit

        def gross_debit(self):
            self.gross_debit = {}
            for quem_pagou in self.recibos:
                total = 0
                for recibo in self.recibos[quem_pagou]:
                    for involvidos in recibo.recibo:
                        try:
                            total += sum([valor for item, valor in recibo.recibo[involvidos]])
                        except:
                            raise ValueError('Error: Invalid price')
                self.gross_debit[quem_pagou] = total

            return self.gross_debit

        def update(self):
            dividas = self.debts()
            recibos_str = self.recibos_str()
            gross_debit = self.gross_debit()
            net_debit = self.net_debit()

            return str

        def __str__(self):
            str = self.update()
            #pyperclip.copy(str)
            return str

    class Grupo:
        def __init__(self,pessoas, nome=''):
            self.pessoas = pessoas
            self.nome = nome

    class Recibo:
        def __init__(self, quem_pagou, recibo, total_=None, nome=None):
            self.quem_pagou = quem_pagou
            self.recibo = recibo
            self.total = total_
            self.nome = nome

            self.produtos = set()
            self.involvidos = set(quem_pagou)

            for involvido in recibo:
                if isinstance(involvido, Grupo):
                    self.involvidos.update(involvido.pessoas)
                else:
                    self.involvidos.add(involvido)
                for produto, valor in recibo[involvido]:
                    self.produtos.add(produto)
            if total_ != None:
                total = 0
                for involvidos in recibo:
                    total += sum([valor for item, valor in recibo[involvidos]])
                if round(total,2) != round(total_,2):
                    raise ValueError(f'Total of receipt wrong! {round(total,2)} != {round(total_,2)}')
        def __str__(self):
            txt = ''
            for involvido in self.recibo:
                for item,valor in self.recibo[involvido]:
                    if valor == None:
                        return 'Error: Invalid price'
                    if isinstance(involvido, Grupo):
                        txt += f'{item} - {round(valor,2)} - {involvido.nome}\n'
                    else:
                        txt += f'{item} - {round(valor, 2)} - {involvido}\n'
            return f'{self.nome}----\n{txt}TOTAL = {self.total}\n'

#GUI
if 1:

    SCREEN_W, SCREEN_H = Window.width, Window.height

    big_font = dp(16)
    medium_font = dp(14)
    small_font = dp(11)

    icon_width = dp(48)
    action_button_height = dp(60)

    WIDGETLINE_H = dp(50)


    class Line(Widget):
        def __init__(self, **kwargs):
            super().__init__(**kwargs)
            self.size_hint_y = None
            self.size_hint_x=0.9
            self.pos_hint={'center_x':0.5}
            self.height = 1
            with self.canvas:
                Color(0.5, 0.5, 0.5, 1)  # cinza
                self.rect = Rectangle(pos=self.pos, size=self.size)
            # Atualiza posição e tamanho quando o widget mudar
            self.bind(pos=self.update_rect, size=self.update_rect)

        def update_rect(self, *args):
            self.rect.pos = self.pos
            self.rect.size = self.size
    class SmartScrollView_b(ScrollView):
        def __init__(self, orientation='vertical', **kwargs):
            super().__init__(**kwargs)
            self.orientation = orientation
            self.do_scroll_y = orientation == 'vertical'
            self.do_scroll_x = orientation == 'horizontal'
            self.touch_start = None
            self.grabbed = False

        def on_touch_down(self, touch):
            if self.collide_point(*touch.pos):
                self.touch_start = touch.pos
                self.grabbed = False  # ainda não sabemos a direção
            return super().on_touch_down(touch)

        def on_touch_move(self, touch):
            if self.touch_start and not self.grabbed:
                dx = abs(touch.x - self.touch_start[0])
                dy = abs(touch.y - self.touch_start[1])

                if dx > dy and self.do_scroll_x:
                    touch.grab(self)
                    self.grabbed = True
                    return super().on_touch_move(touch)
                elif dy > dx and self.do_scroll_y:
                   # touch.grab(self)
                   # self.grabbed = True
                    return False
                    return super().on_touch_move(touch)
                else:
                    return False
            elif touch.grab_current is self:
                return super().on_touch_move(touch)

            return super().on_touch_move(touch)

        def on_touch_up(self, touch):
            if touch.grab_current is self:
                touch.ungrab(self)
                self.grabbed = False
                self.touch_start = None
                return True
            return super().on_touch_up(touch)
    class SmartScrollView(ScrollView):
        def __init__(self, orientation='vertical', **kwargs):
            super().__init__(**kwargs)
            self.orientation = orientation
            self.do_scroll_x = False
            self.do_scroll_y = False
            self.touch_start = None
            self.lock = False

        def _is_touch_on_interactive_child(self, touch):
            # Percorre todos os descendentes para detectar botões, TextFields etc.
            for child in self.walk():
                if hasattr(child, 'on_press') or hasattr(child, 'on_touch_down'):
                    if child.collide_point(*touch.pos):
                        return True
            return False

        def on_touch_down(self, touch):
            if self._is_touch_on_interactive_child(touch):
                return super().on_touch_down(touch)
            self.touch_start = touch.pos
            self.lock = False
            return super().on_touch_down(touch)

        def on_touch_move(self, touch):
            if self.touch_start is None:
                return super().on_touch_move(touch)

            dx = touch.x - self.touch_start[0]
            dy = touch.y - self.touch_start[1]
            threshold = 5

            if not self.lock and (abs(dx) > threshold or abs(dy) > threshold):
                # Decide a direção do scroll
                if abs(dx) > abs(dy) and self.orientation == 'horizontal':
                    self.do_scroll_x = True
                    self.do_scroll_y = False
                    self.lock = True
                elif abs(dy) > abs(dx) and self.orientation == 'vertical':
                    self.do_scroll_y = True
                    self.do_scroll_x = False
                    self.lock = True

            # Passa sempre o evento para o ScrollView
            return super().on_touch_move(touch)

        def on_touch_up(self, touch):
            self.do_scroll_x = False
            self.do_scroll_y = False
            self.touch_start = None
            self.lock = False
            return super().on_touch_up(touch)


    class InnerScrollView(RecycleView):

        def __init__(self, **kwargs):
            super().__init__(**kwargs)

        def on_scroll_move(self, touch):
            if self.collide_point(touch.x, touch.y):
                # Vertical scrolling
                if abs(touch.dy) > abs(touch.dx):
                    touch.ud[self._get_uid('svavoid')] = True
                    return False
                # Horizontal scrolling
                else:
                    return super(InnerScrollView, self).on_scroll_move(touch)
    class Title(MDBoxLayout):
        def __init__(self, text):
            super().__init__(orientation='vertical',size_hint_y=None, height=dp(110))
            self.title_label = MDLabel(text=text, font_style='H3', theme_text_color='Primary',
                    halign='center', valign='middle', pos_hint={'center_y':0.5})
            self.add_widget(self.title_label)
    class Save(MDBoxLayout):
        def __init__(self, action_list, **kwargs):
            super().__init__(**kwargs, size=(dp(200),dp(40)),size_hint=(None,None))
            self.action_list = action_list
            self.name = MDTextField(hint_text="Groups name",
                mode="rectangle",
                font_size=medium_font)
            self.confirm = MDIconButton(icon='check')
            self.confirm.bind(on_release=self.close_action_list)
            self.add_widget(self.name)
            self.add_widget(self.confirm)

        def close_action_list(self, *args):
            Clock.schedule_once(self.action_list.update_list_size, 0.1)
    class Load(MDBoxLayout):
        def __init__(self, name, f, M, action_list, **kwargs):
            self.M = M
            self.f = f
            self.action_list = action_list
            super().__init__(**kwargs, size=(dp(200),dp(40)),size_hint=(None,None))
            self.name = MDRaisedButton(text=name, size_hint_y=None, height=dp(40))
            self.name.bind(on_release=self.action_list.toggle_actions)
            self.trash = MDIconButton(icon='trash-can', size=(icon_width, icon_width))
            self.add_widget(self.name)
            self.add_widget(self.trash)
            self.trash.bind(on_release=self.remove_from_parent)

        def remove_from_parent(self, *args):
            self.M.data[self.f].pop(self.name.text)
            self.parent.remove_widget(self)
            Clock.schedule_once(self.action_list.update_list_size, 0.1)
    class FloatingList(FloatLayout):
        def __init__(self, toggle_button, **kwargs):
            super().__init__(**kwargs)
            self.actions = []
            self.opened = False
            self.toggle_button = toggle_button
            self.anim_time = 0.2

            # ScrollView do menu (adicionado primeiro para ficar atrás do botão)
            self.scroll_view = ScrollView(
                size_hint=(None, None),
                size=(dp(220), 0),
                opacity=0,
                scroll_type=['content', 'bars'],  # permite arrastar pelo conteúdo
                bar_width=dp(5),
                bar_pos_y='left'
            )

            with self.scroll_view.canvas.before:
                app = MDApp.get_running_app()
                self.bg_color = Color(*app.theme_cls.bg_dark) # branco com alpha
                self.bg_color.a = app.low_transparency
                self.bg_rect = RoundedRectangle(
                    pos=self.scroll_view.pos,
                    size=self.scroll_view.size,
                    radius=[dp(12)]  # raio dos cantos
                )

            # atualizar pos/size do fundo quando scroll_view mudar
            self.scroll_view.bind(pos=self.update_bg, size=self.update_bg)

            self.scroll_box = BoxLayout(orientation='vertical',
            spacing=dp(10),
            padding=[dp(20), dp(20), dp(10), dp(10)],
            size_hint_y=None,
            )

            self.scroll_box.bind(minimum_height=self.scroll_box.setter('height'))

            self.scroll_view.add_widget(self.scroll_box)
            self.add_widget(self.scroll_view)

            self.toggle_button.bind(on_release=self.toggle_actions)
            self.toggle_button.bind(pos=self.update_position, size=self.update_position)

            # Botões do menu
            self.button_height = dp(40)
            self.scroll_view_max_height = dp(200)

        def update_bg(self, *args):
            self.bg_rect.pos = self.scroll_view.pos
            self.bg_rect.size = self.scroll_view.size

        def update_position(self, *args):
            self.x_offset = -dp(30)
            self.y_offset = dp(10)
            self.scroll_view.pos = (
                self.toggle_button.x + self.x_offset,
                self.toggle_button.top + self.y_offset
            )

        def update_widgets(self, widgets):
            self.scroll_box.clear_widgets()
            self.actions = []
            for widget in widgets:
                widget.bind(on_release=self.on_action_click)
                self.scroll_box.add_widget(widget)
                self.actions.append(widget)

        def toggle_actions(self, *instance):
            total_height = min(self.scroll_box.height, self.scroll_view_max_height)
            if not self.opened:
                self.scroll_view.height = 0
                self.scroll_view.opacity = 1

                self.anim = Animation(height=total_height, duration=self.anim_time)
            else:
                self.anim = Animation(height=0, duration=self.anim_time)
                self.anim.bind(on_complete=lambda *args: setattr(self.scroll_view, 'opacity', 0))

            self.anim.start(self.scroll_view)
            self.opened = not self.opened



        def update_list_size(self, *args):
            total_height = min(self.scroll_box.height, self.scroll_view_max_height)
            if total_height != self.scroll_view_max_height:
                anim = Animation(height=total_height, duration=self.anim_time)
                anim.start(self.scroll_view)

        def on_action_click(self, instance):
            self.toggle_actions(None)
    class TitleScrollPlusAction(Screen):
        def __init__(self, M, data_key, unit_widget, save_hint, title, **kwargs):
            super().__init__(**kwargs)  # passa argumentos para BoxLayout
            self.M = M
            self.unit_widget = unit_widget
            self.data_key = data_key
            self.data_sets = self.M.data.get(data_key, {})
            self.save_hint = save_hint

            root = FloatLayout()
            self.add_widget(root)

            # BoxLayout centrado
            self.main_layout = MDBoxLayout(orientation="vertical",size_hint=(0.85, 1),  pos_hint={"center_x": 0.5, "center_y": 0.5},  spacing=dp(10))
            root.add_widget(self.main_layout)
            self.root = root

            # MDLabel
            self.title = Title(title) #----------
            self.main_layout.add_widget(self.title)

            # ScrollView
            self.scroll = ScrollView(size_hint_y=1) #---------
            self.main_layout.add_widget(self.scroll)

            # Layout interno do ScrollView
            self.scroll_box = MDBoxLayout(orientation='vertical', size_hint_y=None, spacing=dp(10),padding=[0,dp(20),0,dp(10)])
            self.scroll_box.bind(minimum_height=self.scroll_box.setter('height'))
            self.scroll.add_widget(self.scroll_box)

            # Botão "+"
            self.action_box = MDBoxLayout(orientation='horizontal',
                                          padding=[dp(40), dp(10), dp(40), dp(10)],
                                          size_hint_y=None, height=1.5*action_button_height) #-------
            self.plus_button = MDFloatingActionButton(icon='plus', pos_hint={'center_y':0.5})
            self.plus_button.bind(on_release=self.add_unit_widget)
            self.action_button = MDFloatingActionButton(pos_hint={'center_y':0.5})
            self.action_list = FloatingList(self.action_button)

            self.action_box.add_widget(self.action_button)
            self.action_box.add_widget(Widget())
            self.action_box.add_widget(self.plus_button)
            self.main_layout.add_widget(self.action_box)

            self.add_widget(self.action_list)
            self.action_list_update()

            if 0:
                app = MDApp.get_running_app()
                widgets = [self.title, self.action_box, self.main_layout, self]
                colors = [[0,0.5,0,1], [0,0,0.5,1], [0.5,0,0,1], [0.5,0.5,0,0]]
                transparencies = [0.4]*3+[1]

                for widget, color, transparency in zip(widgets, colors, transparencies):
                    with widget.canvas.before:
                        bg_color = Color(*color)
                        bg_color.a = transparency
                        bg_rect = RoundedRectangle(pos=self.pos, size=self.size, radius=[dp(15)])
                        self.bind(pos=lambda *args: self.update_bg(widget, bg_rect, *args), size=lambda *args: self.update_bg(widget, bg_rect, *args))
        def update_bg(self, widget, bg_rect, *args):
            bg_rect.size = self.size
            bg_rect.pos = self.pos
        def action_list_update(self):
            self.widgets = []
            save = Save(self.action_list)
            save.name.hint_text = self.save_hint
            self.widgets.append(save)
            self.widgets[0].confirm.bind(on_release=self.save)

            for key, val in self.data_sets.items():
                self.widgets.append(Load(key, self.data_key, self.M, self.action_list))
                self.widgets[-1].name.bind(on_release=self.load)
            self.action_list.update_widgets(self.widgets)

        def load(self, instance, *args):
            self.scroll_box.clear_widgets()
            data_set = self.data_sets.get(instance.text)
            for key, val in data_set.items():
                unit_widget = self.add_unit_widget()
                unit_widget.load(key, val)

        def save(self, *args):
            try:
                save = self.widgets[0]
                data_set_name = save.name.text
                new_data = {}
                for child in self.scroll_box.children:
                    key, val = child.get_data()
                    new_data[key] = val
                self.M.data[self.data_key][data_set_name] = new_data

                self.M.save_data()
                self.action_list_update()
            except Exception as e:
                print('Error:', e)


        def add_unit_widget(self, *args):
            unit_widget = self.unit_widget(self.M)
            self.scroll_box.add_widget(unit_widget)
            return unit_widget
    class GroupScreen(TitleScrollPlusAction):
        def __init__(self, M, **kwargs):
            data_key = 'group sets'
            unit_widget = GroupBox
            save_hint = 'Groups name'
            super().__init__(M, data_key=data_key, unit_widget=unit_widget, save_hint=save_hint, title='Groups', **kwargs)
            self.action_button.icon='account-group'

        def get_groups(self):
            groups = []
            for group_box in self.scroll_box.children:
                group = group_box.group
                if group != None:
                    groups.append(group)
            return groups
    class ReceiptMainScreen(TitleScrollPlusAction):
        def __init__(self, M, **kwargs):
            data_key = 'receipt sets'
            unit_widget = ReceiptBox
            save_hint = 'Receipts name'
            super().__init__(M, data_key=data_key, unit_widget=unit_widget, save_hint=save_hint, title='Receipts', **kwargs)
            self.action_button.icon='playlist-edit'
    class GroupBox(MDBoxLayout):
        def __init__(self, M, **kwargs):
            self.M = M
            super().__init__(orientation='vertical', size_hint_y=None, height=2*WIDGETLINE_H, **kwargs)
            self.group = None
            # Cabeçalho
            box1 = MDBoxLayout(orientation='horizontal', size_hint_y=None, height=WIDGETLINE_H)
            box2 = MDBoxLayout(orientation='horizontal', size_hint_y=None, height=WIDGETLINE_H)
            self.name_input = MDTextField(
                hint_text="Group name",
                mode="line",
                font_size=medium_font)

            self.people_input = MDTextField(
                hint_text="Involved (sep. comma)",
                mode="line",
                font_size=medium_font
            )

            self.name_input.bind(text=self.text_changed)
            remove_btn = MDIconButton(icon='trash-can', size=(icon_width, icon_width))
            remove_btn.bind(on_release=lambda *_: self.remove_from_parent())

            box1.add_widget(self.name_input)
            box1.add_widget(remove_btn)

            # Linha dos envolvidos

            box2.add_widget(self.people_input)
            self.people_input.bind(text=self.text_changed)
            self.box1 = box1
            self.box2 = box2
            self.remove_btn = remove_btn
            self.add_widget(box1)
            self.add_widget(box2)
        def text_changed(self, instance, value):
            pessoas = self.str_list(self.people_input.text)
            nome = self.name_input.text.strip()
            if nome == '' or pessoas == ['']:
                self.group = None
            else:
                self.group = Grupo(pessoas, nome)
        def str_list(self, string):
            return [i.strip() for i in string.split(',')]

        def load(self, key, val):
            self.name_input.text = key
            self.people_input.text = ', '.join(val)

        def get_data(self):
            return self.name_input.text, self.str_list(self.people_input.text)
        def remove_from_parent(self):
            if self.parent:
                self.parent.remove_widget(self)
    class ReceiptBox(MDBoxLayout):
        def __init__(self, M, **kwargs):
            super().__init__(
                orientation='vertical',
                size_hint_y=None,
                height=2 * WIDGETLINE_H,
                spacing=dp(5),  # Adiciona espaçamento entre os widgets
                padding=[dp(5), dp(5), dp(5), dp(5)],  # Adiciona padding nas laterais
                **kwargs
            )
            self.M = M

            box1 = MDBoxLayout(orientation='horizontal', size_hint_y=None, height=WIDGETLINE_H, spacing=dp(10))
            box2 = MDBoxLayout(orientation='horizontal', size_hint_y=None, height=WIDGETLINE_H, spacing=dp(10))
            self.box1 = box1
            self.box2 = box2
            # Checkbox com tamanho fixo
            self.checkbox = MDCheckbox(
                size_hint_x=None,
                width=dp(30),  # Um bom tamanho para o checkbox
                active=True
            )

            # Campos de texto, se ajustam ao espaço disponível
            self.name_input = MDTextField(
                hint_text="Receipt name",
                mode="line",
                font_size=medium_font
            )
            self.payer_input = MDTextField(
                hint_text="Who payed",
                mode="line",
                font_size=medium_font
            )
            self.total_input = MDTextField(
                hint_text="Total",
                input_filter="float",  # Ajuda a validar a entrada
                mode="line",
                font_size=medium_font,
            )

            # Botões de ícone com tamanho fixo
            self.remove_receipt_btn = MDIconButton(
                icon='trash-can',
                size_hint_x=None,
                width=icon_width
            )
            self.remove_receipt_btn.bind(on_release=self.remove_receipt_btn_f)

            self.receipt_btn = MDIconButton(
                icon='pencil',
                size_hint_x=None,
                width=icon_width
            )
            self.receipt_btn.bind(on_release=self.receipt_btn_f)

            # Adicionar os widgets ao layout na ordem desejada
            box1.add_widget(self.checkbox)
            box1.add_widget(self.name_input)
            box2.add_widget(self.payer_input)
            box2.add_widget(self.total_input)
            box2.add_widget(self.receipt_btn)
            box2.add_widget(self.remove_receipt_btn)
            self.add_widget(box1)
            self.add_widget(box2)

            # receipt boxes
            try:
                receipt_screens = self.M.RMS.receipt_screens
            except:
                self.M.RMS.receipt_screens = {}
                receipt_screens = self.M.RMS.receipt_screens
            if len(receipt_screens) == 0:
                i = 0
            else:
                i = max(receipt_screens.keys()) + 1
            self.index = i
            receipt_screens[i] = self
            self.receipt_screen = ReceiptScreen(self.M, self, name=str(i))
            self.M.add_widget(self.receipt_screen)
        def receipt_btn_f(self, *args):
            self.receipt_screen.update()
            self.M.move_screen('receipt', str(self.index))

        def get_data(self):
            receipt_dict = self.receipt_screen.get_receipt_dict()
            return self.name_input.text, {'checkbox': self.checkbox.state, 'payer': self.payer_input.text,
                                          'total': self.total_input.text, 'receipt dict':receipt_dict}

        def load(self, key, val):
            self.name_input.text = key
            self.checkbox.state = val.get('checkbox', 'normal')  # default 'normal'
            self.payer_input.text = val.get('payer', '')
            self.total_input.text = val.get('total', '')
            receipt_dict = val.get('receipt dict', {})
            self.receipt_screen.load(receipt_dict)
        def remove_receipt_btn_f(self, *args):
            self.M.remove_widget(self.receipt_screen)
            self.parent.remove_widget(self)
    class ReceiptScreen(Screen):
        def __init__(self, M, receipt_box, **kwargs):
            super().__init__(**kwargs)
           # self.name = name
            self.M = M
            self.receipt_box = receipt_box

            # FloatLayout root
            self.root_layout = FloatLayout()
            self.add_widget(self.root_layout)

            # MainLayout centrado
            self.main_layout = MDBoxLayout(
                orientation='vertical',
                size_hint=(0.9, 0.9),
                pos_hint={'center_x': 0.5, 'center_y': 0.5},
                spacing=dp(10)
            )
            self.root_layout.add_widget(self.main_layout)

            # Header

            self.title = Title('Test')
            self.header = MDBoxLayout(orientation='horizontal', size_hint_y=None, height=dp(70),padding=[0]*4)
            self.header.add_widget(self.title)

            # Botão "Voltar"
            self.back_btn = MDIconButton(
                icon='arrow-left',
                size_hint_x=None,
                width=icon_width
            )
            self.back_btn.bind(on_release=self.go_back)
            self.header.add_widget(self.back_btn)
            self.main_layout.add_widget(self.header)

            # Botão para adicionar envolvidos
            self.add_involved_btn = MDRaisedButton(
            text="+ Involved",
            icon="plus",
            width = self.main_layout.width,
            size_hint_x=None,
            font_style='H5')
            self.add_involved_btn.bind(on_release=self.add_involved)
            self.main_layout.add_widget(self.add_involved_btn)

            # Scroll horizontal para os envolvidos
            self.involved_scroll = ScrollView( size_hint=(1, 1),
                                              # do_scroll_y = False, do_scroll_x = True,
                                               bar_width=dp(10))
            self.involved_list = {}
            self.involved_list_layout = MDBoxLayout(
                spacing=dp(8),
                size_hint_x=None,
                padding = [0,dp(10),0,dp(10)])
            self.involved_list_layout.bind(minimum_width=self.involved_list_layout.setter('width'))
            self.involved_scroll.add_widget(self.involved_list_layout)
            self.main_layout.add_widget(self.involved_scroll)
            #Clock.schedule_once(self.widget_bgs,5)

        def widget_bgs(self, *args):
            app = MDApp.get_running_app()

            t = 0.2
            wct = [
                (self.involved_scroll, [1,0,0,t]),
              #  (self.GS.action_button, [1, 0, 0, t]),
               # (self.GS.plus_button, [0, 1, 0, t]),
                #(self.navigation_bar, [0,1,0,t]),
                (self.involved_list_layout.children[-1], [0, 1, 0, t]),
                #(self.GS.action_box, [0,0,1,t]),
                #(self.GS.scroll, [0,1,1,t]),
                   ]

            for widget, color in wct:
                with widget.canvas.before:
                    bg_color = Color(*color)
                    bg_rect = RoundedRectangle(pos=widget.pos, size=widget.size, radius=[dp(15)])

                    self.bind(pos=lambda *args: self.update_bg(widget, bg_rect, *args),
                              size=lambda *args: self.update_bg(widget, bg_rect, *args))
        def update_bg(self, widget, bg_rect, *args):
            bg_rect.size = widget.size
            bg_rect.pos = widget.pos
        def go_back(self, *args):
            self.manager.transition.direction = 'right'
            self.manager.current = 'mm'
        def update(self):
            self.title.title_label.text = self.receipt_box.name_input.text
        def add_involved(self, *_):
            new_involved = InvolvedBox(self.involved_list_layout)
            if len(self.involved_list) == 0:
                self.involved_list[0] = new_involved
            else: self.involved_list[max(self.involved_list.keys())] = new_involved
            self.involved_list_layout.add_widget(new_involved)
            return new_involved
        def get_receipt_dict(self):
            def get_involved(involved_txt):
                groups = self.M.GS.get_groups()
                for group in groups:
                    if involved_txt == group.nome:
                        return group
                pessoas = involved_txt.split(',')
                pessoas = [pessoa.strip() for pessoa in pessoas]
                return Grupo(pessoas, nome=involved_txt)

            receipt_dict = {}

            for involved_box in self.involved_list_layout.children:
                involved_txt = involved_box.people_input.text
                involved = get_involved(involved_txt)
                receipt_dict[involved] = []

                for prod_box in involved_box.prod_list.children[:-1]:
                    name = prod_box.name_input.text
                    value_txt = prod_box.value_input.text
                    try:
                        value = eval(value_txt)
                    except:
                        raise ValueError('Error: Invalid price')
                    receipt_dict[involved].append((name,value))

            self.receipt_dict = receipt_dict
            return receipt_dict
        def load(self, receipt_dict):
            for grupo in receipt_dict:
                new_involved = self.add_involved()
                new_involved.people_input.text = grupo.nome
                for product, price in receipt_dict[grupo]:
                    product_box = new_involved.add_product()
                    product_box.name_input.text = product
                    product_box.value_input.text = str(price)
    class InvolvedBox(MDBoxLayout):
        def __init__(self, involved_list, **kwargs):
            super().__init__(orientation='vertical',
                             size_hint=(None, 1),
                             width = dp(300),
                             size_hint_y = 0.9,
                             pos_hint={'top':1},
                            # padding = [0, 0, 0, dp(10)],
                             **kwargs)
            self.involved_list = involved_list

            # Cabeçalho do Involvido
            self.inv_header = MDBoxLayout(orientation='horizontal', size_hint_y=None, height=WIDGETLINE_H, spacing=dp(10))



            self.people_input = MDTextField(
                hint_text="Involved",
                mode="line",
                font_size=medium_font,
                size_hint_y=None, height=WIDGETLINE_H,
            )
            self.inv_remove = MDIconButton(icon='trash-can', size=(icon_width, icon_width))
            self.inv_remove.bind(on_release=lambda *_: self.involved_list.remove_widget(self))
            self.inv_header.add_widget(self.people_input)
            self.inv_header.add_widget(self.inv_remove)

            # Lista de produtos (scroll vertical dentro de cada box)
            self.prod_scroll = ScrollView(size_hint=(1, 1),
                                               #do_scroll_y=True, do_scroll_x=False
                                               )
            self.prod_list = GridLayout(cols=1, spacing=dp(20), size_hint_y=None, padding=[0,dp(10),0,dp(10)])
            self.prod_list.bind(minimum_height=self.prod_list.setter('height'))
            self.prod_scroll.add_widget(self.prod_list)

            # Botão para adicionar produtos
            self.add_prod_btn = MDRaisedButton(
            text="+ Product",
            icon="plus",
            size_hint_y=None,
            height=WIDGETLINE_H,
            font_style='Subtitle1')

            self.add_prod_btn.bind(on_release=self.add_product)
            self.prod_list.add_widget(self.add_prod_btn)

            # Montagem final
            self.add_widget(self.inv_header)
            self.add_widget(self.prod_scroll)

        def add_product(self, *args):
            prod_box = ProductBox()
            self.prod_list.add_widget(prod_box, index=len(self.prod_list.children) - 1)
            return prod_box
    class ProductBox(MDBoxLayout):
        def __init__(self, **kwargs):
            super().__init__(orientation='horizontal', size_hint_y=None, height=WIDGETLINE_H, spacing=dp(10), **kwargs)

            hint = 'Product'
            self.name_input = MDTextField(
                hint_text=hint,
                mode="fill",
                font_size=medium_font,
                size_hint_y=None, height=WIDGETLINE_H,
            )


            self.value_input = MDTextField(
                hint_text="Price",
                mode="fill",
                font_size=medium_font,
                size_hint_y=None, height=WIDGETLINE_H,
            )

            self.add_widget(self.name_input)
            self.add_widget(self.value_input)

            self.rm_btn = MDIconButton(icon='trash-can', size=(icon_width, icon_width))
            self.rm_btn.bind(on_release=lambda *_: self.parent.remove_widget(self))
            self.add_widget(self.rm_btn)
    class BillScreen(Screen):
        def __init__(self, M, **kwargs):
            super().__init__( **kwargs)  # passa argumentos para MDBoxLayout
            self.M = M
            root = FloatLayout()
            self.add_widget(root)

            self.main_layout = MDBoxLayout(orientation="vertical", size_hint=(0.85, 1), pos_hint={"center_x": 0.5, "center_y": 0.5}, spacing=dp(10))
            root.add_widget(self.main_layout)
            self.root = root

            self.header = Title('Bill')
            self.main_layout.add_widget(self.header)

            self.bill_box = MDBoxLayout(orientation='horizontal',padding=[dp(40), dp(10), dp(40), dp(10)],size_hint_y=None, height=1.5*action_button_height)
            self.left_btn = MDFloatingActionButton(icon='arrow-left', pos_hint={'center_y':0.5})
            self.right_btn = MDFloatingActionButton(icon='arrow-right', pos_hint={'center_y':0.5})
            self.left_btn.bind(on_release=self.left_btn_f)
            self.right_btn.bind(on_release=self.right_btn_f)

           # self.bill_box.add_widget(Widget())
            self.bill_box.add_widget(self.left_btn)
            self.bill_box.add_widget(Widget())
            self.bill_box.add_widget(self.right_btn)
           # self.bill_box.add_widget(Widget())

            self.BSSM = ScreenManager()
            self.main_layout.add_widget(self.BSSM)
            self.main_layout.add_widget(self.bill_box)

            self.debt_screen = DebtScreen(name='debt_screen')
            self.receipt_screen = BS_ReceiptScreen(name='receipt_screen')
            self.debit_screen = DebitScreen(name='debit_screen')
            self.BSSM.add_widget(self.debt_screen)
            self.BSSM.add_widget(self.receipt_screen)
            self.BSSM.add_widget(self.debit_screen)


            #self.main_layout.add_widget(self.conta_txt)
        def left_btn_f(self, *args):
            self.BSSM.transition = SlideTransition(direction='right')
            if self.BSSM.current == 'receipt_screen':
                self.BSSM.current = 'debt_screen'
            elif self.BSSM.current == 'debit_screen':
                self.BSSM.current = 'receipt_screen'
            elif self.BSSM.current == 'debt_screen':
                self.BSSM.current = 'debit_screen'
        def right_btn_f(self, *args):
            self.BSSM.transition = SlideTransition(direction='left')
            if self.BSSM.current == 'debt_screen':
                self.BSSM.current = 'receipt_screen'
            elif self.BSSM.current == 'receipt_screen':
                self.BSSM.current = 'debit_screen'
            elif self.BSSM.current == 'debit_screen':
                self.BSSM.current = 'debt_screen'

        def update(self):
            C = Conta()
            error = ''
            scroll_box = self.M.RMS.scroll_box
            for unit_widget in scroll_box.children:
                if unit_widget.checkbox.active == True:
                    receipt_screen = unit_widget.receipt_screen
                    payer = unit_widget.payer_input.text
                    receipt_name = unit_widget.name_input.text
                    total = float(unit_widget.total_input.text) if unit_widget.total_input.text != '' else None
                    try:
                        receipt_dic = receipt_screen.get_receipt_dict()
                        receipt = Recibo(payer, receipt_dic, total, receipt_name)
                        C.adicionar(receipt)
                    except Exception as e:
                        error += f'{receipt_name} - {str(e)}\n'
            if error == '':
                try:
                    self.receipt_screen.update(*C.recibos_str())
                    self.debt_screen.update(C.debts())
                    self.debit_screen.update(C.gross_debit(), C.net_debit())
                except Exception as e:
                    error += f'{str(e)}\n'

                #self.gastos_bill_box.text = C.gross_debit_txt
            if error != '':
                #self.conta_txt.text = error
                self.receipt_screen.update({'error':{error:error}}, {'error':[Recibo('error',{Grupo('error','error'):[(error,0)]}, total_=0, nome='error')]})
                #self.debt_screen.txt.text = error
                self.debit_screen.net.text = error
                self.debit_screen.gross.text = error
    class BS_ReceiptScreen(Screen):
        def __init__(self, **kwargs):
            super().__init__(**kwargs)
            # root and main_layout
            if 1:
                root = FloatLayout()
                self.add_widget(root)

                # MDBoxLayout centrado
                self.main_layout = MDBoxLayout(
                    orientation="vertical",
                    size_hint=(0.9, 0.9),  # ocupa 90% da largura e altura
                    pos_hint={"center_x": 0.5, "center_y": 0.5},  # centro do Screen
                    spacing=10
                )
                root.add_widget(self.main_layout)
                self.root = root
            self.title = MDLabel(text='Receipts', size_hint_y=None, height=WIDGETLINE_H, font_style='H4')
            self.receipts_txt = ''
            self.copy_button = MDIconButton(icon='content-copy')
            self.copy_button.bind(on_release=self.copy)
            self.header = MDBoxLayout(orientation='horizontal', size_hint_y=None, height=WIDGETLINE_H)
            self.main_layout.add_widget(self.header)
            self.header.add_widget(self.title)
            self.header.add_widget(self.copy_button)

            self.receipt_scroll = ScrollView(size_hint=(1, 1))
            self.receipts_box = MDBoxLayout(size_hint_y=None,spacing=dp(5), orientation='vertical', padding=[dp(10)]*4)
            self.receipts_box.bind(minimum_height=self.receipts_box.setter('height'))
            self.receipt_scroll.add_widget(self.receipts_box)
            self.main_layout.add_widget(self.receipt_scroll)

        def copy(self, *args):
            Clipboard.copy(self.receipts_txt)
        def update(self, receipt_str_dic, receipt_dic):
            self.receipts_box.clear_widgets()
            app = MDApp.get_running_app()
            print(receipt_dic)
            self.receipts_txt = ''
            if 1:
                for payer, receipts in receipt_dic.items():
                    payer_receipts_box = MDBoxLayoutBG(app.theme_cls.primary_color, orientation='vertical', size_hint=(1,None), spacing=dp(10), padding=[dp(10)]*4)
                    payer_label = ShapedLabel(app.theme_cls.accent_color,text=payer, height=WIDGETLINE_H, size_hint=(None,None), padding=[dp(5)]*4, halign='center')
                    payer_receipts_box.add_widget(payer_label)
                    self.receipts_box.add_widget(payer_receipts_box)
                    self.receipts_txt += f'{payer}\n'
                    for receipt in receipts:
                        receipt_box = BS_ReceiptBox(receipt, size_hint_y=None)
                        payer_receipts_box.add_widget(receipt_box)
                        self.receipts_txt += f'{receipt}\n'


    class MDBoxLayoutBG(MDBoxLayout):
        def __init__(self, color=[0]*4, **kwargs):
            super().__init__(**kwargs)

            self.bind(minimum_height=self.update_box, minimum_width=self.update_box)
            with self.canvas.before:
                self.bg_color = Color(*color)
                self.bg_rect = RoundedRectangle(pos=self.pos, size=self.size, radius=[dp(15)])
            self.bind(pos=self.update_bg, size=self.update_bg)

        def update_bg(self, *args):
            self.bg_rect.size = self.size
            self.bg_rect.pos = self.pos

        def update_box(self, *args):
            self.height = self.minimum_height
            self.width = self.minimum_width
    class BS_ReceiptBox(MDBoxLayoutBG):
        def __init__(self, receipt, **kwargs):
            app = MDApp.get_running_app()

            super().__init__(color=app.theme_cls.primary_light, orientation='vertical', spacing=dp(10), padding=[dp(10)]*4,**kwargs)

            print('-------x')
            print(receipt)
            quem_pagou = receipt.quem_pagou
            recibo = receipt.recibo
            total = receipt.total
            nome = receipt.nome

            self.receipt_name_label = WrapLabel(app.theme_cls.accent_color, text=nome, height=WIDGETLINE_H, size_hint=(None,None), padding=[dp(5)]*4, halign='center')
            self.receipt_total_label = WrapLabel(app.theme_cls.accent_color, text=f'{total}€', height=WIDGETLINE_H, size_hint=(None,None), padding=[dp(5)]*4, halign='center')
            self.receipt_header = MDBoxLayoutBG(orientation='horizontal', size_hint_y=None, height=WIDGETLINE_H, spacing=dp(20))
            self.receipt_header.add_widget(self.receipt_name_label)
            self.receipt_header.add_widget(self.receipt_total_label)
            self.add_widget(self.receipt_header)

            self.receipt_box = MDBoxLayoutBG(app.theme_cls.accent_color, orientation='vertical', size_hint_y=None, padding=[dp(10)]*4)
            self.add_widget(self.receipt_box)
            n_lines = 0
            txt = ''
            for involvido in recibo:
                for item,valor in recibo[involvido]:
                    if valor == None:
                        text = 'Error: Invalid price'
                    else:
                        if isinstance(involvido, Grupo):
                            involvido_str = involvido.nome
                        else:
                            involvido_str = involvido
                        text = f'{item} - {round(valor, 2)}€ - {involvido_str}'
                       # item_label = ShapedLabel(color=[0.5]*4,text=text)
                        label = WrapLabel(color=[0.0]*4,text=text, padding=[dp(5)]*4)
                        self.receipt_box.add_widget(label)


                    txt += f'{text}\n'
                    n_lines += 1

        def update_children_width(self, *args):
            for child in self.receipt_box.children:
                child.width = self.receipt_box.width
        def update_box_size(self, box, label):
            if box.height != label.texture_size[1]:
                box.height = label.texture_size[1]

    class DebtBox(MDBoxLayout):
        def __init__(self, inputs, **kwargs):
            super().__init__(**kwargs, orientation='horizontal', size_hint=(1,None), padding=[dp(10)]*4)
            app = MDApp.get_running_app()
            transacaox, transacaoy, valor = inputs

            self.add_widget(ShapedLabel(app.theme_cls.accent_color, text=transacaox, valign='center',pos_hint={'centet_y':0.5}, size_hint=(None,None), padding=[dp(5)]*4, halign='center'))
            self.add_widget(ShapedLabel(color=[0.0]*4,text='owes', size_hint=(None,None), padding=[dp(5)]*4, halign='center'))

            self.add_widget(ShapedLabel(app.theme_cls.accent_color, text=transacaoy, valign='center',pos_hint={'centet_y':0.5}, size_hint=(None,None), padding=[dp(5)]*4, halign='center'))
            self.add_widget(ShapedLabel(color=[0.0] * 4, text=f'{valor}€', size_hint=(None,None), padding=[dp(5)]*4, halign='center'))
            self.bind(minimum_height=self.update_box, minimum_width=self.update_box)

            with self.canvas.before:
                self.bg_color = Color(*app.theme_cls.primary_light)
                self.bg_rect = RoundedRectangle(pos=self.pos, size=self.size, radius=[dp(15)])
            self.bind(pos=self.update_bg, size=self.update_bg)
        def update_bg(self, *args):
            self.bg_rect.size = self.size
            self.bg_rect.pos = self.pos
        def update_box(self, *args):
            self.height = self.minimum_height
            self.width = self.minimum_width
    class DebtScreen(Screen):
        def __init__(self, **kwargs):
            super().__init__(**kwargs)
            #root and main_layout
            if 1:
                root = FloatLayout()
                self.add_widget(root)

                # MDBoxLayout centrado
                self.main_layout = MDBoxLayout(
                    orientation="vertical",
                    size_hint=(0.9, 0.9),  # ocupa 90% da largura e altura
                    pos_hint={"center_x": 0.5, "center_y": 0.5},  # centro do Screen
                    spacing=10
                )
                root.add_widget(self.main_layout)
                self.root = root
            self.header = MDBoxLayout(orientation='horizontal', size_hint_y=None, height=1.5*WIDGETLINE_H)
            self.title = MDLabel(text='Debts', size_hint_y=None, height=1.5*WIDGETLINE_H, font_style='H4')

            self.scroll_view = ScrollView(size_hint_y=0.8)
            self.scroll_box = MDBoxLayout(orientation='vertical',size_hint_y=None, spacing=dp(10), padding=[dp(10),0,dp(10),0])
            self.scroll_box.bind(minimum_height=self.scroll_box.setter("height"))
            self.scroll_view.add_widget(self.scroll_box)
            self.divida_txt = ''
            self.copy_button = MDIconButton(icon='content-copy')
            self.copy_button.bind(on_release=self.copy)
            self.main_layout.add_widget(self.header)
            self.header.add_widget(self.title)
            self.header.add_widget(self.copy_button)
            self.main_layout.add_widget(self.scroll_view)

        def copy(self, *args):
            Clipboard.copy(self.divida_txt)

        def update(self, dividas):
            self.scroll_box.clear_widgets()
            self.divida_txt = ''
            for divida in dividas:
                self.divida_txt += f'{divida[0]} deve {divida[1]} {divida[2]}€\n'
                print(divida)
                debt_box = DebtBox(divida)
                self.scroll_box.add_widget(debt_box)
    class ShapedLabel(MDLabel):
        def __init__(self, color, **kwargs):

            super().__init__(**kwargs)
            with self.canvas.before:
                self.bg_color = Color(*color)
                self.bg_rect = RoundedRectangle(pos=self.pos, size=self.texture_size, radius=[dp(15)])

            #self.bind(texture_size=self.update_bg, pos=self.update_bg)
            #Clock.schedule_once(self.update_size, 0)
            self.size_hint = (None, None)
            self.bind(texture_size=self._on_tex, pos=self._update_bg, size=self._update_bg)

        def _on_tex(self, *args):
            # size to texture + padding exactly once per change
            w = self.texture_size[0]
            h = self.texture_size[1]
            self.size = (w, h)
            self._update_bg()

        def _update_bg(self, *args):
            width = self.texture_size[0] + 2 * self.padding[0]
            height = self.texture_size[1] + 2 * self.padding[1]
            self.bg_rect.size = (width, height)
            self.bg_rect.pos = (self.center_x - width / 2, self.center_y - height / 2,)
        def update_size(self, *args):
            width = self.texture_size[0]
            height = self.texture_size[1]
            self.size = (width, height)
            Clock.schedule_once(self.update_size, 0)
            self.update_bg()
        def update_bg(self, *args):
            # largura e altura baseadas no texto + padding
            width = self.texture_size[0] + 2 * self.padding[0]
            height = self.texture_size[1] + 2 * self.padding[1]
            self.bg_rect.size = (width, height)
            self.bg_rect.pos = (self.center_x - width / 2, self.center_y - height / 2,)
    class WrapLabel(MDLabel):
        def __init__(self, color, **kw):
            super().__init__(**kw)
            # visual (optional)
            with self.canvas.before:
                self._bgc = Color(*color)
                self._bgr = RoundedRectangle(pos=self.pos, size=(0, 0), radius=[dp(15)])

            # parent controls width; we control height
            self.size_hint_x = 1
            self.size_hint_y = None
            self.valign = 'top'
            self.shorten = False
            self.text_size = (None, None)

            # one reflow per frame when something relevant changes
            self._reflow_trigger = Clock.create_trigger(self._reflow, 0)

            # when added to a parent, when our width changes, or when texture updates → reflow
            self.bind(parent=lambda *_: self._reflow_trigger(),
                      width=lambda *_: self._reflow_trigger(),
                      texture_size=lambda *_: self._reflow_trigger(),
                      pos=self._sync_bg, size=self._sync_bg)

            # first reflow next frame
            self._reflow_trigger()

        def _reflow(self, _dt):
            # wrap to our current width (after layout), then set height from texture
            px = self.padding[0] if isinstance(self.padding, (list, tuple)) else float(self.padding or 0)
            py = self.padding[1] if isinstance(self.padding, (list, tuple)) else float(self.padding or 0)

            self.text_size = (max(1, self.width - 2 * px), None)
            self.texture_update()  # ensure texture_size is fresh
            self.height = self.texture_size[1] + 2 * py
            self._sync_bg()

        def _sync_bg(self, *args):
            self._bgr.pos = self.pos
            self._bgr.size = self.size
    class DebitScreen(Screen):
        def __init__(self, **kwargs):
            super().__init__(**kwargs)
            # root and main_layout
            if 1:
                root = FloatLayout()
                self.add_widget(root)

                # MDBoxLayout centrado
                self.main_layout = MDBoxLayout(
                    orientation="vertical",
                    size_hint=(0.9, 0.9),  # ocupa 90% da largura e altura
                    pos_hint={"center_x": 0.5, "center_y": 0.5},  # centro do Screen
                    spacing=10
                )
                root.add_widget(self.main_layout)
                self.root = root
            self.header = MDLabel(text='Debit', size_hint=(0.5,0.2), font_style='H4')
            self.box = MDBoxLayout(orientation='horizontal', size_hint=(1,1), spacing=10)
            self.txt_mode = 0
            if self.txt_mode:
                self.gross = MDLabel(text='', size_hint=(0.5,1), font_style='Subtitle1')
                self.net = MDLabel(text='', size_hint=(0.5,1), font_style='Subtitle1')
            else:
                app = MDApp.get_running_app()
                color = app.theme_cls.primary_light
                color2 = app.theme_cls.accent_color
                self.gross = MDBoxLayoutBG(color=color, orientation='vertical', padding=[dp(10)]*4, spacing=dp(10))
                self.net = MDBoxLayoutBG(color=color, orientation='vertical', padding=[dp(10)]*4, spacing=dp(10))
                self.gross.add_widget(WrapLabel(color=color2, text='Gross debit', padding=[dp(5)]*4, size_hint_y=None, height=WIDGETLINE_H))
                self.net.add_widget(WrapLabel(color=color2, text='Net debit', padding=[dp(5)]*4, size_hint_y=None, height=WIDGETLINE_H))

                self.gross_scroll = ScrollView(size_hint_y=1)
                self.net_scroll = ScrollView(size_hint_y=1)
                self.gross_box = MDBoxLayoutBG(color=color2, orientation='vertical', padding=[0]*4, size_hint_y=None, spacing=0)
                self.net_box = MDBoxLayoutBG(color=color2,orientation='vertical', padding=[0]*4, size_hint_y=None, spacing=0)
                self.gross_box.bind(minimum_height=self.gross_box.setter('height'))
                self.net_box.bind(minimum_height=self.net_box.setter('height'))

                self.gross_scroll.add_widget(self.gross_box)
                self.net_scroll.add_widget(self.net_box)

                self.gross.add_widget(self.gross_scroll)
                self.net.add_widget(self.net_scroll)


            self.main_layout.add_widget(self.header)
            self.main_layout.add_widget(self.box)
            self.box.add_widget(self.gross)
            self.box.add_widget(self.net)
        def update(self, gross_debit, net_debit):
            if self.txt_mode:
                gross_txt = 'Gross debit\n'
                for pessoa in gross_debit:
                    gross_txt += f'{pessoa} - {round(gross_debit[pessoa], 2)}\n'
                self.gross.text = gross_txt

                net_txt = 'Net debit\n'
                for pessoa in net_debit:
                    net_txt += f'{pessoa} - {round(net_debit[pessoa], 2)}\n'
                self.net.text = net_txt
            else:
                debits = [gross_debit, net_debit]
                layouts = [self.gross_box, self.net_box]
                for i in range(2):
                    debit, layout = debits[i], layouts[i]
                    layout.clear_widgets()
                    for pessoa in debit:
                        text = f'{pessoa} - {round(debit[pessoa], 2)}€'
                        #label = MDLabel(text=text,halign="left",valign="top",text_size=(None, None),  size_hint_y=None,height=dp(20))
                        label = ShapedLabel(color=[0.0]*4,text=text, size_hint=(None,None), padding=[dp(5)]*4)
                        label.text_size = (None, None)

                        layout.add_widget(label)
    class MDToggleIconButton(ToggleButtonBehavior, MDIconButton):
        def __init__(self, **kwargs):
            super().__init__(**kwargs)
        # cor do ícone quando ativo
            self.theme_text_color = "Custom"
            self.active_color = self.theme_cls.primary_color
            self.inactive_color = [0.5, 0.5, 0.5, 1]
            self.md_bg_color = self.active_color
            self.md_bg_color[3] = 0
            self.text_color = self.inactive_color
            self.ripple_alpha = 0
            self.dt = 0.016
            self.anim_speed = 3

        def on_touch_down(self, touch):
            if self.collide_point(*touch.pos):
                if self.state == 'down':
                    # botão já ativo, não faz nada
                    return True  # cancela a propagação
            return super().on_touch_down(touch)

        def on_state(self, instance, value):
            if value == 'down':  # quando pressionado
                self.text_color = [1, 1, 1, 1]
                self.anim_event = Clock.schedule_interval(self.anim_color_on, self.dt)
            else:
                self.text_color = self.inactive_color
                self.anim_event = Clock.schedule_interval(self.anim_color_off, self.dt)


        def get_group_buttons(self):
            """Return all buttons in the same group"""
            if not self.group:
                return []
            parent = self.parent
            while parent:
                # Look for siblings in the same parent
                group_buttons = [c for c in parent.children
                                 if isinstance(c, MDToggleIconButton) and c.group == self.group]
                if group_buttons:
                    return group_buttons
                parent = parent.parent
            return []

        def anim_color_on(self, *args):
            step = self.anim_speed * self.dt
            diff = 1 - self.md_bg_color[3]
            if diff > 0.005:  # mínimo para evitar jitter
                self.md_bg_color[3] += step
            else:
                self.md_bg_color[3] = 1
                if self.anim_event:
                    self.anim_event.cancel()
                    self.anim_event = None
            return True

        def anim_color_off(self, *args):
            step = self.anim_speed * self.dt
            diff = self.md_bg_color[3]
            if diff > 0.005:
                self.md_bg_color[3] -= step
            else:
                self.md_bg_color[3] = 0
                if self.anim_event:
                    self.anim_event.cancel()
                    self.anim_event = None
            return True
    class MainLayout(ScreenManager):
        def __init__(self,app, **kwargs):
            super().__init__(**kwargs)
            self.A = app

            self.load_data()

            self.grupos = []

            self.MM_screen = Screen(name='mm')
            self.MM_layout = MDBoxLayout(orientation='vertical')
            self.MM_manager = ScreenManager()

            self.navigation_bar = MDBoxLayout(orientation='horizontal', size_hint_y=None, height=dp(90),spacing=dp(20),padding=[dp(10),dp(10),dp(10),dp(10)])
            self.group_nav = MDToggleIconButton(icon='account-group', group='nav', pos_hint={'center_y':0.5})
            self.receipt_nav = MDToggleIconButton(icon='playlist-edit', group='nav', pos_hint={'center_y':0.5})
            self.bill_nav = MDToggleIconButton(icon='cash', group='nav', pos_hint={'center_y':0.5})

            self.group_nav.bind(on_release=self.nav_f)
            self.receipt_nav.bind(on_release=self.nav_f)
            self.bill_nav.bind(on_release=self.nav_f)

            self.navigation_bar.add_widget(Widget())
            self.navigation_bar.add_widget(self.group_nav)
            self.navigation_bar.add_widget(Widget())
            self.navigation_bar.add_widget(self.receipt_nav)
            self.navigation_bar.add_widget(Widget())
            self.navigation_bar.add_widget(self.bill_nav)
            self.navigation_bar.add_widget(Widget())
            self.group_nav.state = 'down'

            self.MM_layout.add_widget(self.MM_manager)
            self.MM_layout.add_widget(Line())
            self.MM_layout.add_widget(self.navigation_bar)
            self.MM_screen.add_widget(self.MM_layout)
            self.add_widget(self.MM_screen)

            GS = GroupScreen(self, name='gs')
            RMS = ReceiptMainScreen(self, name='rms')
            BS = BillScreen(self, name='bs')
            self.all_screens = {'gs':GS,'rms':RMS,'bs':BS}

            # container dentro do scroll
            self.MM_manager.add_widget(GS)
            self.MM_manager.add_widget(RMS)
            self.MM_manager.add_widget(BS)
            self.GS = GS
            self.RMS = RMS
            self.BS = BS

            if 0:
                self.RMS.add_unit_widget()
                self.GS.add_unit_widget()
            else:
                if len(self.RMS.action_list.scroll_box.children) >= 2:
                    for screen in [self.GS, self.RMS]:
                        action_list = screen.action_list
                        scroll_view = action_list.scroll_view
                        scroll_view.height = 0
                        scroll_view.opacity = 1
                        scroll_view.opened = False

                        load_btn = action_list.scroll_box.children[0].name
                        screen.load(load_btn)
            Clock.schedule_once(self.widget_bgs,4)





        def widget_bgs(self, *args):
            app = MDApp.get_running_app()

            t = 0.2
            wct = [
                (self.GS.title, [1,0,0,t]),
              #  (self.GS.action_button, [1, 0, 0, t]),
               # (self.GS.plus_button, [0, 1, 0, t]),
                #(self.navigation_bar, [0,1,0,t]),
                (self.GS.title.title_label, [0, 1, 0, t]),
                (self.GS.action_box, [0,0,1,t]),
                (self.GS.scroll, [0,1,1,t]),
                   ]

            for widget, color in wct:
                with widget.canvas.before:
                    bg_color = Color(*color)
                    bg_rect = RoundedRectangle(pos=widget.pos, size=widget.size, radius=[dp(15)])

                    self.bind(pos=lambda *args: self.update_bg(widget, bg_rect, *args),
                              size=lambda *args: self.update_bg(widget, bg_rect, *args))
        def update_bg(self, widget, bg_rect, *args):
            bg_rect.size = widget.size
            bg_rect.pos = widget.pos


        def nav_f(self, instance, *args):
            if instance == self.group_nav:
                self.move_screen('nav', 'gs')
            elif instance == self.receipt_nav:
                self.move_screen('nav', 'rms')
            else:
                print('bs')
                self.move_screen('nav','bs')

        def save_data(self):
            try:
                # 1. salva num ficheiro temporário
                with open(TEMP_PATH, "wb") as f:
                    pkl.dump(self.data, f)

                # 2. substitui o ficheiro original
                os.replace(TEMP_PATH, DATA_PATH)  # ⚡ seguro, overwrite atómico
            except Exception as e:
                if TEMP_PATH.exists():
                    TEMP_PATH.unlink()  # remove ficheiro temporário se deu erro
                raise e

        def load_data(self):
            if DATA_PATH.exists():
                with open(DATA_PATH, "rb") as f:
                    self.data = pkl.load(f)
            else:
                self.data = {'group sets': {}, 'receipt sets': {}}
        def on_touch_down(self, touch):
            touch.start_x = touch.x
            touch.start_y = touch.y
            return super().on_touch_down(touch)

        def on_touch_up(self, touch):
            dx = touch.x - getattr(touch, 'start_x', touch.x)
            dy = touch.y - getattr(touch, 'start_y', touch.y)

            if abs(dx) > abs(dy) and abs(dx) > 40:  # swipe horizontal
                if dx < 0:  # esquerda
                    if self.MM_manager.current == 'gs':
                        self.move_screen('nav', 'rms')
                    elif self.MM_manager.current == 'rms':
                        self.move_screen('nav', 'bs')
                else:  # direita
                    if self.MM_manager.current == 'rms':
                        self.move_screen('nav', 'gs')
                    elif self.MM_manager.current == 'bs':
                        self.move_screen('nav', 'rms')

            return super().on_touch_up(touch)

        def cooldown(self, f, name):
            if self.MM_manager.transition.is_active:
                # Verifica novamente em 0.05s se a transição terminou
                Clock.schedule_once(lambda dt: self.cooldown(f, name), 0.0)
            else:
                # Agora a transição terminou, pode mover a tela
                self.move_screen(f, name)

        def move_screen(self, f,name):
            if self.MM_manager.transition.is_active:
                    self.cooldown(f, name)
                    return
            if f == 'receipt':
                self.transition = SlideTransition(direction='left')
                self.current = name
            if f == 'nav':
                nav_dict = {'gs': self.group_nav, 'rms': self.receipt_nav, 'bs': self.bill_nav}
                if name == 'bs':
                    self.BS.update()
                if self.MM_manager.current == 'gs':
                    if self.GS.action_list.opened:
                        self.GS.action_list.toggle_actions()
                    nav_dict['gs'].state = 'normal'
                    self.MM_manager.transition = SlideTransition(direction='left')
                elif self.MM_manager.current == 'bs':
                    nav_dict['bs'].state = 'normal'
                    self.MM_manager.transition = SlideTransition(direction='right')
                else:
                    if self.RMS.action_list.opened:
                        self.RMS.action_list.toggle_actions()
                    nav_dict['rms'].state = 'normal'
                    if name == 'bs':
                        self.MM_manager.transition = SlideTransition(direction='left')
                    else:
                        self.MM_manager.transition = SlideTransition(direction='right')
                nav_widget = nav_dict[name]
                nav_widget.state = 'down'
                self.MM_manager.current = name




    class MyApp(MDApp):
        def build(self):
            self.transparency = 0.8
            self.low_transparency = 0.9
            self.theme_cls.primary_palette = "Teal"
            self.theme_cls.accent_palette = 'Teal'
            self.theme_cls.accent_hue = "50"
            self.theme_cls.theme_style = "Light"  # ou "Dark"
            self.layout = MainLayout(self)

            return self.layout

        def on_stop(self):
            pass
            #data = self.layout.get_data()
           # with open(SAVE_FILE, "w", encoding="utf-8") as f:
                #pass
                #json.dump(data, f, ensure_ascii=False, indent=2)
if __name__ == "__main__":
    MyApp().run()


