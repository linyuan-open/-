# from itertools import combinations
# import time
import os
from ortools.sat.python import cp_model

def getAnalysisFile(path):
    students=[]
    with open(path,'r',encoding='utf_8')as f:
        #人数
        n=int(f.readline().strip())
        for i in range(n):
            #第一行，号，本周最小值班次数，最大
            line = f.readline().split()
            a = line[0]
            min_duty = int(line[1])
            max_duty = int(line[2])
            name=line[3]

            #第二行，20个01，每天的第一节、每天的第二节。。。
            line = f.readline().split()
            if len(line) < 20:
                print(f"afl读取{a}同学的日程时出错")
                return
            else:
                # schedule= [line[:5], line[5:10], line[10:15], line[15:20]]
                schedule=[int(x)for x in line]
                #新增一个不在文件里的done属性，算法里使用，已值班次数
            students.append({'id': a, 'min_duty': min_duty, 'max_duty': max_duty, 'schedule': schedule,'name':name,'done':0})
        print("gaf加载完毕")
    return students,n

def askForLeave(afl_students,path,n):
    print("这里是请假1模块，在值班表结果出来前修改有空/没空")
    while True:
        flag=input("需要退出请假1模块吗？请输入y或n。（退出:y/继续请假:n）")
        if flag=='y':
            with open(path,'w',encoding='utf_8')as f:
                f.write(str(n))
                f.write("\n")
                for student in afl_students:
                    stu_content=str(student['id'])+' '+str(student['min_duty'])+' '+str(student['max_duty'])+' '+str(student['name'])+'\n'
                    f.write(stu_content)
                    # 将列表元素转换为字符串并用空格分隔
                    stu_schedule = " ".join(str(item) for item in student['schedule'])+'\n'
                    f.write(stu_schedule)
            print("afl模块即将结束，请假结果已保存")
            return afl_students
        elif flag=='n':
            afl_id=input("请输入学号")
            afl_date=input("请输入下周有事的日期（例：周一有事，输入数字 1 。）")
            afl_class=input("请输入当天有事的课次（例：下午7-8节课有事，输入数字 4 。）")
            session=(int(afl_class)-1)*5+int(afl_date)-1
            # for student in afl_students:可遍历不可改。保存时可用，这里不行。
            for i in range(n):
                if afl_students[i]['id']==afl_id:
                    result=afl_students[i]['schedule'][session]
                    if result==0 or result==1:
                        print(f"学号{afl_id}周{afl_date}课次{afl_class}，查询结果：{result}（0=没空，1=有空）")
                        result=input("请输入新的空闲情况（输入一个数字。0=没空，1=有空）")
                        afl_students[i]['schedule'][session]=result
                        print("已记录修改，暂未保存至文件，请跟随程序引导继续操作")
                    else:
                        print("请检查学号、日期、课次是否输错，或联系管理员")
        else:
            print("输入有误，请重新输入y或n（退出请假1模块:y/继续请假:n）")

def availableCount(students,path,fn):
    # 把每个时间段有空的同学name放进列表，并检查是否都>2人
    available_name = []
    available_num=[]
    flag=1
    for i in range(20):
        available_name.append([])
        available_num.append(0)
        for student in students:
            if student['schedule'][i]==0:
                available_name[i].append(student['name'])
                available_num[i]+=1
        if available_num[i] < 2:
            print(f"周{i%5+1}的第{i//5+1}大节课仅{available_name[i]}{available_num[i]}人有空，请先在 请假 板块进行修改")
            flag=0

    with open(path,'w',encoding='utf-8') as f:
        f.write(f"{fn}统计信息\n")
        f.write("1.各时间段有空人数如图\n")
        f.write(str(available_num[:5])+'\n')
        f.write(str(available_num[5:10])+'\n')
        f.write(str(available_num[10:15])+'\n')
        f.write(str(available_num[15:20])+'\n')
        f.write("2.各时间段有空人数及姓名总览：\n")
    for i in range(20):
        with open(path,'a',encoding='utf-8') as f:
            f.write(f"周{i%5+1}的第{i//5+1}大节课有  {available_num[i]}人有空：{available_name[i]}\n")

    if flag==0:
        print("找完了，快去改")

    return available_name

# def algorithm(students,available,path):
#     # 预计算学生名字到索引的映射
#     name_to_index = {student['name']: idx for idx, student in enumerate(students)}
#     n = len(students)
#
#     # 预计算每个学生在剩余时间段的可用次数
#     # 创建一个二维数组，remaining_avail[i][j]表示学生i从时间段j到结束的可用时间段数
#     remaining_avail = [[0] * 21 for _ in range(n)]
#     for i in range(n):
#         count = 0
#         for j in range(19, -1, -1):
#             if students[i]['schedule'][j]==0:
#                 count += 1
#             remaining_avail[i][j] = count
#
#     assignment = [None] * 20  # 每个时间段分配两名同学
#     solutions = []
#
#     def dfs(index):
#         if index<6:
#             print(time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(time.time())))
#             print(f"1.dfs-{index}正在启动")
#         if index == 20:
#             solutions.append(assignment[:])
#             return
#
#         # 获取当前时间段的所有可能同学组合
#         avail_list = available[index]#20个时间段，取某一时间段的空余人名
#         possible_pairs = list(combinations(avail_list, 2))#一个大列表里面很多元组，每个元组里两个人名，任意组合
#
#         for pair in possible_pairs:
#             s1, s2 = pair#两个人名
#             # 使用预计算的映射获取学生索引
#             s1_idx = name_to_index[s1]
#             s2_idx = name_to_index[s2]
#
#             student_s1 = students[s1_idx]
#             student_s2 = students[s2_idx]
#
#             # 检查这两个同学是否还可以值班
#             if student_s1['done'] < student_s1['max_duty'] and student_s2['done'] < student_s2['max_duty']:
#                 # 分配这两位同学
#                 assignment[index] = pair
#                 student_s1['done'] += 1
#                 student_s2['done'] += 1
#                 if index<6:
#                     print(time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(time.time())))
#                     print(f"2.当前分配{assignment}")
#
#                 # 检查剩余时间段是否足够满足所有同学的最小值班次数
#                 R = 19 - index  # 剩余时间段数
#                 total_required = 0
#                 valid = True
#
#                 # 检查每个同学是否都能满足最小值班要求
#                 #为了和上面大循环的student区分，这里改成student2
#                 for k in range(n):
#                     student2=students[k]
#
#                     # 同学k最多还能值班的次数
#                     cap = min(remaining_avail[k][index+1], student2['max_duty'] - student2['done'])
#                     # 同学k还需要值班的次数
#                     required = max(0, student2['min_duty'] - student2['done'])
#
#                     if required > cap:
#                         print("出差了11111111")
#                         valid = False
#                         break
#
#                     total_required += required
#
#                 #数一下一共有什么条件
#                 # 要填满两张表--只要从dfs20出去就行
#                 # 不能有人超过最大值班次数--这个for外面的if，done<max
#                 # 最小值班次数--如果比剩余值班位小，说明有人不能值班，正对应下面的判定
#                 # 有空。2人。--dfs刚开始获取所有有空的人名，组合元组
#                 # 检查总需求是否超过剩余值班机会
#                 if valid and total_required <= 2 * R:
#                     if index<6:
#                         print(time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(time.time())))
#                         print(f"3.即将从dfs{index}进入下一层dfs{index+1}")
#                     dfs(index + 1)
#                     if index<6:
#                         print(time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(time.time())))
#                         print(f"4.dfs{index+1}已返回上一层")
#
#                 # 回溯
#                 student_s1['done'] -= 1
#                 student_s2['done'] -= 1
#                 assignment[index] = None
#                 if index<6:
#                     print(f"5.回溯后{assignment}")
#         #算法核心for pair in possible_pairs结束位置
#         if index<6:
#             print(time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(time.time())))
#             print("6.本dfs顺序执行完毕")
#
#     dfs(0)
#
#     if len(solutions) == 0:
#         print("No solution found.")
#         return

def algo(n,students):
    num_timeslots = 20#20个时间段

    # 创建模型
    model = cp_model.CpModel()

    # 创建变量：对于每个时间段和每个学生，创建一个布尔变量表示该学生是否在该时间段值班
    assignments = {}
    for t in range(num_timeslots):
        for s in range(n):
            if students[s]['schedule'][t]==0:
                assignments[(t, s)] = model.NewBoolVar(f'assign_t{t}_s{s}')
            else:
                # 如果学生在该时间段不可用，则变量为False，并且我们不需要创建变量，但为了统一处理，可以将其固定为False
                # 实际上，我们只在学生可用时才创建变量，所以不可用的情况不需要处理
                #我的schedule里不是bool，1有课0无课，要改
                pass

    # 约束1：每个时间段恰好有2个学生值班
    for t in range(num_timeslots):
        # 收集该时间段可用的学生对应的变量
        vars_in_slot = []
        for s in range(n):
            if students[s]['schedule'][t]==0:
                vars_in_slot.append(assignments[(t, s)])
        model.Add(sum(vars_in_slot) == 2)
        # model.AddExactlyK(vars_in_slot, 2)可能版本问题，不存在。。k这个方法

    # 约束2：每个学生的值班次数在最小和最大之间
    for s in range(n):
        vars_for_student = []
        for t in range(num_timeslots):
            if students[s]['schedule'][t]==0:
                vars_for_student.append(assignments[(t, s)])
        model.Add(sum(vars_for_student) >= students[s]['min_duty'])
        model.Add(sum(vars_for_student) <= students[s]['max_duty'])

    # 求解
    solver = cp_model.CpSolver()
    status = solver.Solve(model)

    # 输出结果
    if status == cp_model.OPTIMAL or status == cp_model.FEASIBLE:
        solution=[]
        for t in range(num_timeslots):
            pair=[]
            # print(f'时间段 {t}: ', end='')
            for s in range(n):
                if students[s]['schedule'][t]==0 and solver.Value(assignments[(t, s)]):
                    # print(students[s]['name'], end=' ')
                    pair.append(students[s]["name"])
            # print()
            solution.append(pair)
        return solution
    else:
        print('未找到解决方案。')

def savetable(s,path,students):
    #我的s，solution是1*20的列表，小列表里是两个人名
    day_names = ["周一", "周二", "周三", "周四", "周五"]
    lesson_names = ["第一节", "第二节", "第三节", "第四节"]

    # for i, _ in enumerate(s):
    # 创建两个值班表，每个值班点一个
    table1 = [['' for _ in range(6)] for _ in range(5)]
    table2 = [['' for _ in range(6)] for _ in range(5)]

    # 设置表头
    table1[0][0] = '值班点1'
    table2[0][0] = '值班点2'

    for col in range(1, 6):
        table1[0][col] = day_names[col-1]
        table2[0][col] = day_names[col-1]

    for row in range(1, 5):
        table1[row][0] = lesson_names[row-1]
        table2[row][0] = lesson_names[row-1]


    # 填充值班表
    for lesson in range(4):
        for day in range(5):
            i=lesson*5+day
            studentname1, studentname2 = s[i]

            table1[lesson+1][day+1] = studentname1
            table2[lesson+1][day+1] = studentname2

    # 保存值班表到文件
    with open(path, 'w', encoding='utf-8') as f:
        f.write("值班点1:\n")
        for row in table1:
            line = '\t'.join(str(cell) for cell in row)
            f.write(line + '\n')

        f.write("\n值班点2:\n")
        for row in table2:
            line = '\t'.join(str(cell) for cell in row)
            f.write(line + '\n')

if __name__ == '__main__':
    code_directory=os.path.dirname(os.path.abspath(__file__))
    root_directory=os.path.dirname(code_directory)
    path_data=os.path.join(root_directory,"data")
    fname=input("请输入周序号")
    path_data_num=os.path.join(path_data,str(fname))
    file_num=os.path.join(path_data_num,str(fname)+".txt")
    stu_information,num=getAnalysisFile(file_num)
    #请假
    # stu_information=askForLeave(stu_information,file_data,num)
    file_count=os.path.join(path_data_num,"统计信息.txt")
    avai_name=availableCount(stu_information,file_count,fname)
    path_output=os.path.join(root_directory,"output")
    file_output=os.path.join(path_output,str(fname)+".txt")
    #深度优先搜索dfs算法，已废弃
    # algorithm(stu_information,avai_name,path_output)
    solution=algo(num,stu_information)
    savetable(solution,file_output,stu_information)