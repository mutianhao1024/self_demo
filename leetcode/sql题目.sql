--175. 组合两个表
select p.firstName, p.lastName, a.city, a.state
from Person p
         left join Address a
                   on p.personId = a.personId

--176. 第二高的薪水
select max(Salary) as SecondHighestSalary
from Employee
where Salary < (select max(Salary) from Employee)
--或者
SELECT IFNULL(
               (SELECT DISTINCT salary
                FROM Employee
                ORDER BY salary DESC
                   LIMIT 1 OFFSET 1),
    NULL
) AS SecondHighestSalary;

--177. 第N高的薪水
CREATE FUNCTION getNthHighestSalary(N INT) RETURNS INT
BEGIN
 SET
N = N - 1;
RETURN (SELECT DISTINCT IFNULL(
                                salary, null
                        )
        from Employee
        order by salary desc
    limit 1 offset N
    );
END

--178. 分数排名
SELECT score, DENSE_RANK() OVER (ORDER BY score DESC) AS `Rank`
FROM Scores;

--180. 连续出现的数字
SELECT DISTINCT num AS ConsecutiveNums
FROM (SELECT num,
             LAG(num, 1) OVER (ORDER BY id) AS prev1, LAG(num, 2) OVER (ORDER BY id) AS prev2
      FROM Logs) AS t
WHERE num = prev1
  AND num = prev2;

--181. 超过经理收入的员工
select a.Name as "Employee"
from Employee as a,
     Employee as b
where a.ManagerId = b.id
  and a.Salary > b.Salary

--182. 查找重复的电子邮箱
SELECT email
FROM Person
GROUP BY email
HAVING COUNT(email) > 1;

--183. 从不订购的客户
SELECT name AS Customers
FROM Customers
WHERE id NOT IN (SELECT customerId FROM Orders);
--或者
SELECT c.name AS Customers
FROM Customers c
WHERE NOT EXISTS (SELECT 1
                  FROM Orders o
                  WHERE o.customerId = c.id);

--184. 部门工资最高的员工
select d.name as Department, e.name as Employee, e.salary as Salary
from Employee e
         join Department d on e.departmentId = d.id
where e.salary >=
          all (select salary
               from Employee e1
               where e.departmentId = e1.departmentId)

--185. 部门工资前三高的使用员工
    with ranked_employees as (
    select d.name as Department,
    e.name as Employee,
    e.salary as Salary,
    dense_rank() over (
        partition by e.departmentId
        order by e.salary desc
    ) as salary_rank
    from Employee e
    join Department d on e.departmentId = d.id
)

select Department, Employee, Salary
from ranked_employees
where salary_rank <= 3
order by Department, Salary desc;