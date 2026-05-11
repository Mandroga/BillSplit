#android shape
if 0:
    from kivy.config import Config
    # Definir a janela como portrait
    Config.set('graphics', 'width', '360')   # largura típica de smartphone
    Config.set('graphics', 'height', '640')  # altura típica
    Config.set('graphics', 'resizable', '0') # opcional: impede redimensionar

#import pyperclip
from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.scrollview import ScrollView
from kivy.uix.button import Button
from kivy.uix.textinput import TextInput
from kivy.uix.label import Label
from kivy.uix.gridlayout import GridLayout
from kivy.uix.checkbox import CheckBox
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.screenmanager import ScreenManager, Screen, SlideTransition
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.lang import Builder
from kivy.uix.widget import Widget
from kivy.core.text import Label as CoreLabel
from kivy.animation import Animation
from kivy.properties import BooleanProperty
from kivy.metrics import dp
from kivy.utils import platform
from kivy.graphics import Color, Line
from kivy.uix.togglebutton import ToggleButton
from kivy.uix.behaviors import ToggleButtonBehavior
from kivy.properties import ListProperty

from pathlib import Path
import json
import pickle as pkl
import os

from kivymd.app import MDApp
from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.label import MDLabel
from kivymd.uix.button import MDIconButton
from kivymd.uix.textfield import MDTextField
from kivymd.uix.button import MDFloatingActionButton
from kivymd.uix.selectioncontrol import MDCheckbox
from kivymd.uix.button import MDRaisedButton
from kivymd.uix.anchorlayout import MDAnchorLayout
from kivymd.uix.button import MDFloatingActionButtonSpeedDial
from kivymd.uix.bottomnavigation import MDBottomNavigation, MDBottomNavigationItem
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
            print(pessoas)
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
            print(transacoes.grafo)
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
            return self.recibos_dic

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
                    print(valor)
                    if valor == None:
                        return 'Error: Invalid price'
                    if isinstance(involvido, Grupo):
                        txt += f'{item} - {round(valor,2)} - {involvido.nome}\n'
                    else:
                        txt += f'{item} - {round(valor, 2)} - {involvido}\n'
            return f'{self.nome}----\n{txt}TOTAL = {self.total}\n'

#GUI
if 1:
    a = 0.07
    b = 0.07
    c = 0.07

    SCREEN_W, SCREEN_H = Window.width, Window.height
    BTN_HEIGHT = SCREEN_H * 0.06  # 6% da altura do ecrã
    BTN_WIDTH = SCREEN_W * 0.12  # 12% da largura do ecrã

    BIG_FONT = SCREEN_H * 0.05
    MEDIUM_FONT = SCREEN_H * 0.03
    SMALL_FONT = SCREEN_H * 0.02

    big_font = dp(16)
    medium_font = dp(14)
    small_font = dp(11)

    icon_width = dp(48)

    INVOLVED_W = SCREEN_W*0.45
    WIDGETLINE_H = SCREEN_H*a

    CHECKBOX_WH = (SCREEN_W * a, SCREEN_H*a)
    REMOVEBUTTON_WH = (SCREEN_W*b, SCREEN_H*b)


    class GroupScreen_backup(Screen):
        def __init__(self, M, **kwargs):
            super().__init__(**kwargs)  # passa argumentos para BoxLayout
            self.M = M
            root = FloatLayout()
            self.add_widget(root)

            # BoxLayout centrado
            self.main_layout = MDBoxLayout(
                orientation="vertical",
                size_hint=(0.9, 0.9),  # ocupa 90% da largura e altura
                pos_hint={"center_x": 0.5, "center_y": 0.5},  # centro do Screen
                spacing=dp(10)
            )
            root.add_widget(self.main_layout)
            self.root = root
            self.group_boxes = []

            # MDLabel
            self.label = Title('Groups')
            self.main_layout.add_widget(self.label)

            # Botão "+"
            self.box1 = MDBoxLayout(orientation='horizontal', padding=[dp(40), dp(30), dp(40), dp(30)], spacing=dp(10))
            self.but = PlusButton()
            self.but.bind(on_release=self.add_group)

            # self.but2 = CustomSpeedDial(icon='account-group')
            # self.group_speeddial_update()
            # self.box1.add_widget(self.but2)
            self.group_button = MDFloatingActionButton(icon='account-group')
            self.group_list = FloatingList(self.group_button)

            self.box1.add_widget(self.group_button)
            self.box1.add_widget(Widget())
            self.box1.add_widget(self.but)

            # ScrollView
            self.group_scroll = SmartScrollView(size_hint=(1, 1))
            self.main_layout.add_widget(self.group_scroll)

            # Layout interno do ScrollView
            self.group_container = MDBoxLayout(orientation='vertical', size_hint_y=None, spacing=dp(10),
                                               padding=[0, dp(10), 0, dp(10)])
            self.group_container.bind(minimum_height=self.group_container.setter('height'))

            self.group_scroll.add_widget(self.group_container)
            self.main_layout.add_widget(self.box1)

            self.add_widget(self.group_list, index=len(self.children))
            self.group_list_update()

        # self.main_layout.add_widget(self.but)

        def group_speeddial_update(self):
            self.widgets = []
            self.widgets.append(Save())
            self.widgets[0].confirm.bind(on_release=self.save_group_set)
            data = self.M.data
            group_sets = data.get('group sets', {})
            for group_set_name, group_set in group_sets.items():
                self.widgets.append(Load(group_set_name, 'group sets', self.M))
                self.widgets[-1].name.bind(on_release=self.load_group_set)
            self.but2.update_widgets(self.widgets)

        def group_list_update(self):
            self.widgets = []
            self.widgets.append(Save())
            self.widgets[0].confirm.bind(on_release=self.save_group_set)
            data = self.M.data
            group_sets = data.get('group sets', {})
            for group_set_name, group_set in group_sets.items():
                self.widgets.append(Load(group_set_name, 'group sets', self.M))
                self.widgets[-1].name.bind(on_release=self.load_group_set)
            self.group_list.update_widgets(self.widgets)

        def load_group_set(self, instance, *args):
            self.group_container.clear_widgets()
            group_set = self.M.data['group sets'].get(instance.text)
            print(instance.text)
            for group, pessoas in group_set.items():
                print(group, pessoas)
                self.add_group()
                group_box = self.group_boxes[-1]
                group_box.name_input.text = group
                group_box.people_input.text = ', '.join(pessoas)

        def save_group_set(self, *args):
            print(self.M.data)
            save = self.widgets[0]
            group_set_name = save.name.text
            self.M.data['group sets'][group_set_name] = {}
            groups = self.get_groups()
            print(groups)
            for group in groups:
                print(group.nome, group.pessoas)
                self.M.data['group sets'][group_set_name][group.nome] = group.pessoas
            print(self.M.data)
            self.M.save_data()
            self.group_speeddial_update()

        def add_group(self, *args):
            group_box = GroupBox()
            self.group_boxes.append(group_box)
            self.group_container.add_widget(group_box)

        def get_groups(self):
            groups = []
            for group_box in self.group_boxes:
                group = group_box.group
                if group != None:
                    groups.append(group)
            return group
    class ReceiptMainScreen_backup(Screen):
        def __init__(self, M, **kwargs):
            super().__init__(**kwargs)
            self.M = M

            self.receipt_boxes = {}
            self.receipt_screens = {}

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

            # MDLabel "Recibos"
            self.title_label = Title('Receipts')
            self.main_layout.add_widget(self.title_label)

            # Botão "+" para adicionar ReceiptBox
            self.add_receipt_btn = PlusButton()
            self.add_receipt_btn.bind(on_release=self.add_receipt)

            # Container para os recibos
            self.receipt_list = {}
            self.receipt_list_layout = MDBoxLayout(orientation='vertical', size_hint_y=None, spacing=dp(20),
                                                   padding=[0, dp(20), 0, dp(20)])
            self.receipt_list_layout.bind(minimum_height=self.receipt_list_layout.setter('height'))
            self.receipt_scroll = SmartScrollView(size_hint=(1, 1))
            self.receipt_scroll.add_widget(self.receipt_list_layout)
            self.main_layout.add_widget(self.receipt_scroll)
            self.main_layout.add_widget(self.add_receipt_btn)

        def add_receipt(self, *args):
            receipt = ReceiptBox(self.M)
            self.receipt_list_layout.add_widget(receipt)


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

    class PlusButton(MDFloatingActionButton):
        def __init__(self, **kwargs):
            super().__init__(
                icon="plus",
                **kwargs
            )
    class RemoveButton(MDIconButton):
        def __init__(self):
            super().__init__(icon='trash-can', size=(icon_width, icon_width))
    class SmartScrollView(ScrollView):
        def __init__(self, **kwargs):
            super().__init__(**kwargs)
            self.touch_start_x = 0
            self.touch_start_y = 0
            self.is_scroll_mode = False

        def on_touch_down(self, touch):
            # Captura a posição inicial e o toque
            self.touch_start_x = touch.x
            self.touch_start_y = touch.y
            self.is_scroll_mode = False
            return super().on_touch_down(touch)

        def on_touch_move(self, touch):
            dx = abs(touch.x - self.touch_start_x)
            dy = abs(touch.y - self.touch_start_y)

            # Se o modo de rolagem ainda não foi definido
            if not self.is_scroll_mode:
                # Se o movimento vertical for maior que o horizontal E maior que uma pequena tolerância
                if dy > dx and dy > dp(10):
                    # Ativa o modo de rolagem vertical
                    print('scroll')
                    self.is_scroll_mode = True
                # Se for predominantemente horizontal, retorne False imediatamente
                elif dx > dy and dx > dp(10):
                    return False
                # Senão, ainda não temos certeza do movimento, então deixe-o passar
                else:
                    pass
                    #return super().on_touch_move(touch)

            # Se já estamos no modo de rolagem, apenas passe o evento adiante
            if self.is_scroll_mode:
                return super().on_touch_move(touch)

            # Caso contrário, não faça nada
            return False

    class Title(MDLabel):
        def __init__(self, text):
            super().__init__(text=text, size_hint_y=None, height=WIDGETLINE_H, font_style='H3', theme_text_color='Primary',
                    halign='center', valign='middle')

    class Save(MDBoxLayout):
        def __init__(self, **kwargs):
            super().__init__(**kwargs, size=(dp(200),dp(40)),size_hint=(None,None))
            self.name = MDTextField(hint_text="Groups name",
                mode="rectangle",
                font_size=medium_font)
            self.confirm = MDIconButton(icon='check')
            self.add_widget(self.name)
            self.add_widget(self.confirm)


        def on_touch_down(self, touch):
            if self.collide_point(*touch.pos):  # verifica se o toque está dentro do widget
                print("Save", touch.pos)
            return super().on_touch_down(touch)

    class Load(MDBoxLayout):
        def __init__(self, name, f, M, **kwargs):
            self.M = M
            self.f = f
            super().__init__(**kwargs, size=(dp(200),dp(40)),size_hint=(None,None))
            self.name = MDRaisedButton(text=name, size_hint_y=None, height=dp(40))
            self.name.bind(on_release=self.close_action_list)
            self.trash = RemoveButton()
            self.add_widget(self.name)
            self.add_widget(self.trash)
            self.trash.bind(on_release=self.remove_from_parent)

        def close_action_list(self, *args):
            Clock.schedule_once(self.parent.parent.parent.toggle_actions, 0.2)

            #self.parent.parent.parent.update_position()

        def on_touch_down(self, touch):
            if self.collide_point(*touch.pos):  # verifica se o toque está dentro do widget
                print("Load", touch.pos)
            return super().on_touch_down(touch)

        def remove_from_parent(self, *args):
            self.M.data[self.f].pop(self.name.text)
            if self.parent:
                self.parent.remove_widget(self)
    class FloatingList(FloatLayout):
        def __init__(self, toggle_button, **kwargs):
            super().__init__(**kwargs)
            self.actions = []
            self.opened = False
            self.toggle_button = toggle_button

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
                color = MDApp.get_running_app().theme_cls.bg_normal
                c = -0.02
                self.bg_color = Color(color[0]+c, color[1]+c, color[2]+c, 0.9)  # branco com alpha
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
            anim_time = 0.2
            # altura real do conteúdo
            content_height = self.scroll_box.height
            # altura final = min(conteúdo, limite máximo)
            total_height = min(content_height, self.scroll_view_max_height)

            if not self.opened:
                self.scroll_view.height = 0
                self.scroll_view.opacity = 1

                anim = Animation(
                    height=total_height,
                    duration=anim_time
                )
            else:
                anim = Animation(
                    height=0,
                    duration=anim_time
                )
                anim.bind(on_complete=lambda *args: setattr(self.scroll_view, 'opacity', 0))

            anim.start(self.scroll_view)
            self.opened = not self.opened
            print('-')

        def debug(self, *args):
            pass
            #print(self.scroll_view.pos, self.scroll_view.size)
            #print(self.scroll_box.pos, self.scroll_box.size)

        def on_touch_down(self, touch):
            # percorre os filhos
            for child in self.children:
                if child.collide_point(*touch.pos):
                    print(f'Tocou em: {child}')
            # importante: propaga o evento
            return super().on_touch_down(touch)

        def on_action_click(self, instance):
            print(f"Clicou em: {instance.text}")
            self.toggle_actions(None)
    class TitleScrollPlusAction(Screen):
        def __init__(self, M, data_key, unit_widget, save_hint, **kwargs):
            super().__init__(**kwargs)  # passa argumentos para BoxLayout
            self.M = M
            self.unit_widget = unit_widget
            self.data_key = data_key
            self.data_sets = self.M.data.get(data_key, {})
            self.save_hint = save_hint

            root = FloatLayout()
            self.add_widget(root)

            # BoxLayout centrado
            self.main_layout = MDBoxLayout(
                orientation="vertical",
                size_hint=(0.9, 0.9),  # ocupa 90% da largura e altura
                pos_hint={"center_x": 0.5, "center_y": 0.5},  # centro do Screen
                spacing=dp(10)
            )
            root.add_widget(self.main_layout)
            self.root = root

            # MDLabel
            self.title = Title('')
            self.main_layout.add_widget(self.title)

            # ScrollView
            self.scroll = SmartScrollView()
            self.main_layout.add_widget(self.scroll)

            # Layout interno do ScrollView
            self.scroll_box = MDBoxLayout(orientation='vertical', size_hint_y=None, spacing=dp(10),padding=[0,dp(20),0,dp(10)])
            self.scroll_box.bind(minimum_height=self.scroll_box.setter('height'))

            self.scroll.add_widget(self.scroll_box)

            # Botão "+"
            self.action_box = MDBoxLayout(orientation='horizontal', padding=[dp(40), dp(30), dp(40), dp(30)],
                                          spacing=dp(10), size_hint_y=0.3)
            self.plus_button = MDFloatingActionButton(icon='plus')
            self.plus_button.bind(on_release=self.add_unit_widget)
            self.action_button = MDFloatingActionButton()
            self.action_list = FloatingList(self.action_button)

            self.action_box.add_widget(self.action_button)
            self.action_box.add_widget(Widget())
            self.action_box.add_widget(self.plus_button)

            self.main_layout.add_widget(self.action_box)

            self.add_widget(self.action_list)
            self.action_list_update()
        def action_list_update(self):
            self.widgets = []
            save = Save()
            save.name.hint_text = self.save_hint
            self.widgets.append(save)
            self.widgets[0].confirm.bind(on_release=self.save)

            for key, val in self.data_sets.items():
                self.widgets.append(Load(key, self.data_key, self.M))
                self.widgets[-1].name.bind(on_release=self.load)
            self.action_list.update_widgets(self.widgets)

        def load(self, instance, *args):
            self.scroll_box.clear_widgets()
            data_set = self.data_sets.get(instance.text)
            for key, val in data_set.items():
                unit_widget = self.add_unit_widget()
                print('TitleScroll load',key,val)
                unit_widget.load(key, val)

        def save(self, *args):
            try:
                save = self.widgets[0]
                data_set_name = save.name.text
                #self.M.data[self.data_key][data_set_name] = {}
                new_data = {}
                for child in self.scroll_box.children:
                    key, val = child.get_data()
                    print('save',key, val)
                    #self.M.data[self.data_key][data_set_name][key] = val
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
            super().__init__(M, data_key=data_key, unit_widget=unit_widget, save_hint=save_hint, **kwargs)
            self.title.text = 'Groups'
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
            super().__init__(M, data_key=data_key, unit_widget=unit_widget, save_hint=save_hint, **kwargs)
            self.title.text = 'Receipts'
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
            remove_btn = RemoveButton()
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
            print(nome, pessoas)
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
            print('receipt box load', key, val)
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
            self.header = MDBoxLayout(orientation='horizontal', size_hint_y=None, height=WIDGETLINE_H, padding=[0,dp(10),0,dp(10)])
            self.label = Title('')
            self.header.add_widget(self.label)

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
            self.involved_scroll = ScrollView(
                size_hint=(1, 1),
                do_scroll_x=True,
                do_scroll_y=False,
                bar_width=dp(10)
            )
            self.involved_list = {}
            self.involved_list_layout = GridLayout(
                rows=1,  # agora em linha
                spacing=dp(8),
                size_hint_x=None,
                padding = [0,dp(10),0,dp(10)]
            )
            self.involved_list_layout.bind(minimum_width=self.involved_list_layout.setter('width'))
            self.involved_scroll.add_widget(self.involved_list_layout)
            self.main_layout.add_widget(self.involved_scroll)

        def go_back(self, *args):
            self.manager.transition.direction = 'right'
            self.manager.current = 'mm'
        def update(self):
            self.label.text = self.receipt_box.name_input.text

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
            print('load receipt', receipt_dict)
            for grupo in receipt_dict:
                new_involved = self.add_involved()
                new_involved.people_input.text = grupo.nome
                for product, price in receipt_dict[grupo]:
                    print(product, price)
                    product_box = new_involved.add_product()
                    product_box.name_input.text = product
                    product_box.value_input.text = str(price)
    class InvolvedBox(MDBoxLayout):
        def __init__(self, involved_list, **kwargs):
            super().__init__(orientation='vertical',
                             size_hint=(None, 1),
                             width = dp(300),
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
            self.inv_remove = RemoveButton()
            self.inv_remove.bind(on_release=lambda *_: self.involved_list.remove_widget(self))
            self.inv_header.add_widget(self.people_input)
            self.inv_header.add_widget(self.inv_remove)

            # Lista de produtos (scroll vertical dentro de cada box)
            self.prod_scroll = ScrollView(size_hint=(1, 1))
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

            self.rm_btn = RemoveButton()
            self.rm_btn.bind(on_release=lambda *_: self.parent.remove_widget(self))
            self.add_widget(self.rm_btn)


    class BillScreen(Screen):
        def __init__(self, M, **kwargs):
            super().__init__( **kwargs)  # passa argumentos para MDBoxLayout
            self.M = M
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

            self.header = Title('Bill')
            self.main_layout.add_widget(self.header)




            self.bill_box = MDBoxLayout(
                orientation='horizontal',
                spacing=dp(40),
                size_hint_y=None,
                size_hint_x=1,
                height=WIDGETLINE_H,
                pos_hint={"center_x": 0.5, "center_y": 0.5}
            )
            self.left_btn = MDIconButton(icon='arrow-left', size_hint_x=0.5)
            self.left_btn.bind(on_release=self.left_btn_f)
            self.right_btn = MDIconButton(icon='arrow-right', size_hint_x=0.5)
            self.right_btn.bind(on_release=self.right_btn_f)
          #  self.bill_box_anchor.add_widget(self.bill_box)
            self.main_layout.add_widget(self.bill_box)
            self.bill_box.add_widget(Widget())
            self.bill_box.add_widget(self.left_btn)
            self.bill_box.add_widget(self.right_btn)
            self.bill_box.add_widget(Widget())

            self.BSSM = ScreenManager()
            self.main_layout.add_widget(self.BSSM)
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
        def right_btn_f(self, *args):
            self.BSSM.transition = SlideTransition(direction='left')
            if self.BSSM.current == 'debt_screen':
                self.BSSM.current = 'receipt_screen'
            elif self.BSSM.current == 'receipt_screen':
                self.BSSM.current = 'debit_screen'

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
                    self.receipt_screen.update(C.recibos_str())
                    self.debt_screen.update(C.debts())
                    self.debit_screen.update(C.gross_debit(), C.net_debit())
                except Exception as e:
                    error += f'{str(e)}\n'

                #self.gastos_bill_box.text = C.gross_debit_txt
            if error != '':
                #self.conta_txt.text = error
                self.receipt_screen.update({'error':{error:error}})
                self.debt_screen.txt.text = error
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
            self.header = MDLabel(text='Receipts', size_hint_y=None, height=WIDGETLINE_H, font_style='H4')
            self.main_layout.add_widget(self.header)

            self.receipt_scroll = ScrollView(size_hint=(1, 1))
            self.receipt_list = GridLayout(cols=1, spacing=5, size_hint_y=None)
            self.receipt_list.bind(minimum_height=self.receipt_list.setter('height'))
            self.receipt_scroll.add_widget(self.receipt_list)
            self.main_layout.add_widget(self.receipt_scroll)
        def update(self, receipt_dic):
            self.receipt_list.clear_widgets()
            for quem_pagou, receipts_list in receipt_dic.items():
                payer_label = MDLabel(
                    text=quem_pagou,
                    size_hint=(1, None),
                    height=WIDGETLINE_H,
                    font_style='H5',
                    halign="left",  # alinhamento horizontal
                    valign="middle"  # alinhamento vertical
                )
                payer_label.bind(size=lambda s, v: setattr(s, 'text_size', (s.width, None)))
                self.receipt_list.add_widget(payer_label)
                for receipt in receipts_list:
                    receipt_label = MDLabel(
                        text=receipt,
                        size_hint=(1, None),
                        font_style='Subtitle1',
                        halign="left",
                        valign="top"
                    )
                    receipt_label.bind(size=lambda s, v: setattr(s, 'text_size', (s.width, None)))
                    receipt_label.bind(texture_size=lambda s, v: setattr(s, 'height', s.texture_size[1]))
                    self.receipt_list.add_widget(receipt_label)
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
            self.header = MDLabel(text='Debts', size_hint_y=None, height=WIDGETLINE_H, font_style='H4')
            self.txt = MDLabel(text='Groups', size_hint=(1, 1), font_style='Subtitle1')
            self.main_layout.add_widget(self.header)
            self.main_layout.add_widget(self.txt)
        def update(self, dividas):
            print(dividas)
            dividas_txt = 'Debts\n'
            for divida in dividas:
                print(divida)
                transacaox, transacaoy, valor = divida
                dividas_txt += f'{transacaox} owes {transacaoy}: {valor}\n'
            self.txt.text = dividas_txt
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
            self.gross = MDLabel(text='', size_hint=(0.5,1), font_style='Subtitle1')
            self.net = MDLabel(text='', size_hint=(0.5,1), font_style='Subtitle1')

            self.main_layout.add_widget(self.header)
            self.main_layout.add_widget(self.box)
            self.box.add_widget(self.gross)
            self.box.add_widget(self.net)
        def update(self, gross_debit, net_debit):
            gross_txt = 'Gross debit\n'
            for pessoa in gross_debit:
                gross_txt += f'{pessoa} - {round(gross_debit[pessoa], 2)}\n'
            self.gross.text = gross_txt

            net_txt = 'Net debit\n'
            for pessoa in net_debit:
                net_txt += f'{pessoa} - {round(net_debit[pessoa], 2)}\n'
            self.net.text = net_txt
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
                print('down')
                self.text_color = [1, 1, 1, 1]
                self.anim_event = Clock.schedule_interval(self.anim_color_on, self.dt)
            else:
                print('up')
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
            done = True
            step = self.anim_speed * self.dt
            diff = 1 - self.md_bg_color[3]
            if diff > 0.005:  # mínimo para evitar jitter
                done = False
                self.md_bg_color[3] += step
            else:
                self.md_bg_color[3] = 1
            if done:
                if self.anim_event:
                    self.anim_event.cancel()
                    self.anim_event = None
            return True

        def anim_color_off(self, *args):
            done = True
            step = self.anim_speed * self.dt
            diff = self.md_bg_color[3]
            if diff > 0.005:
                done = False
                self.md_bg_color[3] -= step
            else:
                self.md_bg_color[3] = 0
            if done:
                if self.anim_event:
                    self.anim_event.cancel()
                    self.anim_event = None
            return True

    class MainLayout_b(ScreenManager):
        def __init__(self,app, **kwargs):
            super().__init__(**kwargs)
            self.A = app

            self.load_data()

            self.grupos = []

            GS = GroupScreen(self, name='gs')
            RMS = ReceiptMainScreen(self, name='rms')
            BS = BillScreen(self, name='bs')
            self.all_screens = {'gs':GS,'rms':RMS,'bs':BS}

            # container dentro do scroll
            self.add_widget(GS)
            self.add_widget(RMS)
            self.add_widget(BS)
            self.GS = GS
            self.RMS = RMS
            self.BS = BS

            self.RMS.add_unit_widget()
            self.GS.add_unit_widget()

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
                    if self.current == 'gs':
                        self.transition = SlideTransition(direction='left')
                        self.current = 'rms'
                    elif self.current == 'rms':
                        self.transition = SlideTransition(direction='left')
                        self.current = 'bs'
                        self.BS.update()
                else:  # direita
                    if self.current == 'rms':
                        self.transition = SlideTransition(direction='right')
                        self.current = 'gs'
                    elif self.current == 'bs':
                        self.transition = SlideTransition(direction='right')
                        self.current = 'rms'

            return super().on_touch_up(touch)

        def move_screen(self, f,name):
            if f == 'receipt':
                self.transition = SlideTransition(direction='left')
                self.current = name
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

            self.RMS.add_unit_widget()
            self.GS.add_unit_widget()

        def nav_f(self, instance, *args):
            print(instance)
            print(self.group_nav, self.receipt_nav, self.bill_nav)
            if instance == self.group_nav:
                print('gs')
                self.move_screen('nav', 'gs')
            elif instance == self.receipt_nav:
                print('rms')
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
            print('touch_down')
            touch.start_x = touch.x
            touch.start_y = touch.y
            return super().on_touch_down(touch)

        def on_touch_up(self, touch):
            print('touch_up')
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
                Clock.schedule_once(lambda dt: self.cooldown(f, name), 0.05)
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
                if name == 'bs': self.BS.update()

                if self.MM_manager.current == 'gs':
                    nav_dict['gs'].state = 'normal'
                    self.MM_manager.transition = SlideTransition(direction='left')
                elif self.MM_manager.current == 'bs':
                    nav_dict['bs'].state = 'normal'
                    self.MM_manager.transition = SlideTransition(direction='right')
                else:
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
            self.theme_cls.primary_palette = "Teal"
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


