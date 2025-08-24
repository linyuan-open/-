def getAanalysisFile(path):
    students=[]
    with open(path,'r',encoding='utf_8')as f:
        #人数
        num=int(f.readline().strip())
        for i in range(num):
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
            students.append({'id': id, 'min_duty': min_duty, 'max_duty': max_duty, 'schedule': schedule,'name':name})
        print("gaf加载完毕")
    return students

def askForLeave(students):

    return

def availableCount(students):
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

    print("各时间段有空人数如图")
    print(available_num[:5])
    print(available_num[5:10])
    print(available_num[10:15])
    print(available_num[15:20])
    print("各时间段有空人数及姓名总览：")
    for i in range(20):
        print(f"周{i%5+1}的第{i//5+1}大节课有  {available_num[i]}人有空：{available_name[i]}")


    if flag==0:
        print("找完了，快去改")
        return

if __name__ == '__main__':
    import os
    code_directory=os.path.dirname(os.path.abspath(__file__))
    root_directory=os.path.dirname(code_directory)
    path1=os.path.join(root_directory,"data")
    path2=os.path.join(path1,"250106")
    path3=os.path.join(path2,"250106.txt")
    stu_information=getAanalysisFile(path3)
    availableCount(stu_information)