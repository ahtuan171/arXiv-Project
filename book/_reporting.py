"""Web reporting helpers: presentation only; never execute research pipelines."""
from html import escape

import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from IPython.display import HTML, Markdown, display

BLUE, ORANGE, GREEN, GRAY = '#2c7fb8', '#d95f0e', '#31a354', '#767676'


def style():
    plt.rcParams.update({'font.size': 11, 'axes.titlesize': 12, 'axes.labelsize': 11,
                         'axes.spines.top': False, 'axes.spines.right': False,
                         'figure.dpi': 130, 'axes.prop_cycle': plt.cycler(color=[BLUE, ORANGE, GREEN, GRAY])})


def caption(number, text):
    display(Markdown(f'**Hình {number}.** {text}'))


def table(frame, number, text):
    display(HTML(f'<div class="report-table" role="region" tabindex="0" aria-label="Bảng {escape(number)}">'
                 + frame.to_html(border=0, escape=True) + '</div>'))
    display(Markdown(f'**Bảng {number}.** {text}'))


def workflow(labels, number, text):
    """Generate a responsive, selectable-text workflow during notebook execution."""
    nodes = ''.join(f'<li>{escape(label)}</li>' for label in labels)
    display(HTML(f'<figure class="report-flow" aria-label="Hình {escape(number)}: sơ đồ quy trình">'
                 f'<ol>{nodes}</ol></figure>'))
    caption(number, text)


def hierarchy_figure():
    """Schematic node kinds from the inspected HierarchyBuilder implementation."""
    fig, ax = plt.subplots(figsize=(8, 5.3), layout='constrained')
    ax.set(xlim=(0, 1), ylim=(-.05, 1.05)); ax.axis('off')
    nodes = {'root':(.5,.94,'document'), 'head':(.5,.73,'heading'),
             'para':(.12,.49,'paragraph'), 'formula':(.38,.49,'formula'),
             'figure':(.64,.49,'figure'), 'list':(.88,.49,'list'),
             'sent':(.12,.25,'sentence'), 'item':(.88,.25,'item'),
             'item_sent':(.88,.02,'sentence')}
    edges=[('root','head'),('head','para'),('head','formula'),('head','figure'),
           ('head','list'),('para','sent'),('list','item'),('item','item_sent')]
    for source,target in edges:
        x,y,_=nodes[source];xx,yy,_=nodes[target]
        ax.annotate('',(xx,yy+.06),(x,y-.06),arrowprops={'arrowstyle':'->','color':GRAY})
    for x,y,label in nodes.values():
        ax.add_patch(FancyBboxPatch((x-.10,y-.055),.20,.11,boxstyle='round,pad=.006',edgecolor=BLUE,facecolor='#f0f6fa'))
        ax.text(x,y,label,ha='center',va='center',fontsize=11)
    ax.text(.5,1.04,'LaTeX đã gom tệp và chuẩn hóa',ha='center',fontsize=12)
    plt.show()
    caption('2.0','Cây minh họa các kind thực tế; figure dùng cho cả hình và bảng. '
            'Xuất elements (nội dung) và hierarchy (cạnh theo version); bibliography đi luồng riêng.')
