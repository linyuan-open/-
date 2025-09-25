import requests
import os
from lxml import html

def fetch_webpage(url, coo=None, data=None):
    try:
        # 默认请求头
        default_headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        # 发送请求
        response = requests.post(url,cookies=coo,headers=default_headers,data=data)
        # 检查请求是否成功
        response.raise_for_status()
        return response.text

    except requests.exceptions.RequestException as e_f1:
        print(f"请求出错: {e_f1}")
        return None

def analysis(html_file_path):
    # 检查HTML文件是否存在
    if not os.path.isfile(html_file_path):
        raise FileNotFoundError(f"HTML文件不存在: {html_file_path}")

    # 读取HTML文件内容
    try:
        with open(html_file_path, 'r', encoding='utf-8') as file:
            html_content = file.read()
    except Exception as e_a1:
        raise Exception(f"读取HTML文件时出错: {e_a1}")

    # 解析HTML
    try:
        tree = html.fromstring(html_content)
    except Exception as e_a2:
        raise Exception(f"解析HTML时出错: {e_a2}")

    analysis_contents = []

    # tr2-5
    for iii in range(2,6):
        # td2-6
        for j in range(2,7):
            target=tree.xpath(f'//div/table/tr[{iii}]/td[{j}]/div')[0].text
            # 有课的会返回空，没课的&nbsp;会被转换成unicode字符\xa0
            if target=="\xa0":
                analysis_contents.append(0)
            elif not target:
                analysis_contents.append(1)
            else:#如果解析文件里有5说明学校更新了输出的html结构
                analysis_contents.append(5)

    return analysis_contents

#集中命名一些变量
week=input("请输入周序号（例：250201，代表25年第二学期第1周）")
zc=int(week[4])*10+int(week[5])#周次，post字段
year=int(week[:2])-2+int(week[3])#临时性变量，提取年的数字
xnxq01id=f'20{year}-20{year+1}-{1 if int(week[3])==2 else 2}'
min_duty=2#记得计算，2*人数要>值班点数量*20
max_duty=3

#一些路径。_file 文件的绝对路径，_directory目录
# 本文件的绝对路径:  /.../.py
py_ca_file=os.path.abspath(__file__)
# .dirname()获取文件所在目录:  /code
code_directory=os.path.dirname(py_ca_file)
# 再上一级目录: /业务系统
root_directory=os.path.dirname(code_directory)
# /output
output_directory=os.path.join(root_directory, "output")
# 确保目录存在
if not os.path.exists(output_directory):
    os.makedirs(output_directory)
# /data
data_directory=os.path.join(root_directory, "data")
if not os.path.exists(data_directory):
    os.makedirs(data_directory)
# /data/周序号
week_directory=os.path.join(data_directory, week)
if not os.path.exists(week_directory):
    os.makedirs(week_directory)
# 文件地址
id_file=os.path.join(data_directory, "大二成员信息.txt")
output_filename = str(week)+".txt"
analysis_file=os.path.join(week_directory, output_filename)

students = []
with open(id_file, 'r', encoding='utf-8') as f:
    try:
        # 人数。我准备人数固定不变，请假离开等人全改有课1
        num = int(f.readline().strip())
        # strip去除字符串首尾字符，默认空字符

        for _ in range(num):# _代表临时变量
            line = f.readline().split()
            a = line[0]
            name=line[1]
            students.append({'id': a,'name':name})
    except Exception as e_o:
        print("读取成员信息文件时出错:", e_o)

with open(analysis_file, 'w', encoding='utf-8') as f:
    f.write(str(num))
    f.write("\n")

target_url = ""

print("登录网页后，依次点击“教学服务”、“我的课表”、“各类课表查询”，再按“F12”或右键“检查”，点击“应用程序”，复制以下3个值并粘贴")
sid=input("请输入SERVERID")
jid=input("请输入JSESSIONID")
bzb=input("请输入bzb_njw")

cookies = {
    'SERVERID': str(sid),
    'JSESSIONID':str(jid),
    'bzb_njw':str(bzb),
}

for i in range(num):
    # 从这到下面解析前，注释后可以只解析
    post_data = {
        'type': 'xs0101',  #学生0101
        'isview':'1',
        'xsorjsid':'',#学生或教师id，吗，网页上没看到填这个的地方，之前密码也空，但学号下面有了
        'zc':zc, #周次
        'xnxq01id':xnxq01id,#学年学期01id
        'kbjcmsid':'500DF4A38D7C4AE999E278FAC25DA6A3',#课表节次模式id
        'xs0101xm':str(students[i]['name']),
        'xsxx':'',#学生信息，这个在网页上就是空的
        '_xsxx':'',#应该不要紧，别人初始是value=空，这条根本没value属性# <input type="hidden" name="_xsxx" id="_xsxx">
        'xs0101id':str(students[i]['id']),
        'allJxlmc':'1' #仅教学楼，地点得去浏览器下面展开
    }
    print(f"正在向 {target_url} 发送POST请求{i}...")

    # 获取网页内容
    webpage_content = fetch_webpage(
            url=target_url,
            coo=cookies,
            data=post_data,
    )

    if webpage_content:
        kb_filename=str(students[i]['id'])+'.html'
        kb_directory=os.path.join(week_directory, kb_filename)
        #w写，a追加。第一遍先w，保证创建一个全新文件，如果成功再循环，正式的课表数据
        with open(kb_directory, 'w', encoding='utf-8') as f:
           f.write(webpage_content)
        print(f"内容已保存到{kb_directory}")
    else:
        print("未能获取服务器响应")

    # 上面爬的部分被注释时用,也防止if没触发
    kb_filename=str(students[i]['id'])+'.html'
    kb_directory=os.path.join(week_directory, kb_filename)

    print(f"正在解析html文件{i}")
    kb01_list=analysis(kb_directory)
    # 将列表元素转换为字符串并用空格分隔
    kb01_content = " ".join(str(item) for item in kb01_list)+'\n'
    stu_content=str(students[i]['id'])+' '+str(min_duty)+' '+str(max_duty)+' '+str(students[i]['name'])+'\n'
    with open(analysis_file, 'a', encoding='utf-8') as f:
        f.write(stu_content)
        f.write(kb01_content)
    print(f"html文件{i}已解析至{output_filename}")