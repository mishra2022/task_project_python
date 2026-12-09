import { useEffect, useState } from 'react'
import { Routes, Route, Link, useNavigate } from 'react-router-dom'
import api from './api'

function Login({ onLogin }) {
  const [username, setUsername] = useState('')
  const [password, setPassword] = useState('')
  const [error, setError] = useState('')
  async function submit(e) {
    e.preventDefault(); setError('')
    try {
      const { data } = await api.post('/auth/token/', { username, password })
      localStorage.setItem('access', data.access); localStorage.setItem('refresh', data.refresh)
      onLogin()
    } catch { setError('Login failed. Check username and password.') }
  }
  return <main className="panel narrow"><h1>Task Manager</h1><h2>Login</h2><form onSubmit={submit}>
    <label>Username<input value={username} onChange={e=>setUsername(e.target.value)} required /></label>
    <label>Password<input type="password" value={password} onChange={e=>setPassword(e.target.value)} required /></label>
    <button>Login</button>{error && <p className="error">{error}</p>}
  </form><p className="muted">Ask your administrator to create your account.</p></main>
}

function Dashboard({ logout }) {
  const [projects, setProjects] = useState([])
  const [tasks, setTasks] = useState([])
  const [users, setUsers] = useState([])
  const [error, setError] = useState('')
  const [projectName, setProjectName] = useState('')
  const [task, setTask] = useState({project:'', title:'', description:'', priority:'MEDIUM', due_date:'', assigned_to:''})
  const [isAdmin, setIsAdmin] = useState(false)
  const [selectedProject, setSelectedProject] = useState('all')
  const load = async () => {
    try {
      const [p,t,u] = await Promise.all([api.get('/projects/'), api.get('/tasks/'), api.get('/users/')])
      setProjects(p.data); setTasks(t.data); setUsers(u.data)
      const mine = u.data.find(x => x.id === Number(localStorage.getItem('userId')))
      setIsAdmin(mine?.role === 'ADMIN')
    } catch { setError('Unable to load data. Please log in again.') }
  }
  useEffect(() => { load() }, [])
  async function createProject(e) {
    e.preventDefault()
    try { await api.post('/projects/', {name:projectName}); setProjectName(''); load() }
    catch { setError('Only Admin can create projects.') }
  }
  async function createTask(e) {
    e.preventDefault()
    try { await api.post('/tasks/', {...task, project:Number(task.project), assigned_to:Number(task.assigned_to), due_date:new Date(task.due_date).toISOString()}); setTask({...task,title:'',description:''}); load() }
    catch (err) { setError(err.response?.data?.detail || 'Could not create task. Admin access is required.') }
  }
  async function updateStatus(id, status) {
    try { await api.patch(`/tasks/${id}/`, {status}); load() }
    catch (err) { setError(err.response?.data?.status?.[0] || 'Status update failed.') }
  }
  async function closeTask(id) {
    try { await api.post(`/tasks/${id}/close-overdue/`); load() }
    catch { setError('Only Admin can close overdue tasks.') }
  }
  const visibleTasks = selectedProject === 'all' ? tasks : tasks.filter(t => String(t.project) === selectedProject)
  return <main className="container"><header><div><h1>Task & Project Management</h1><p className="muted">Projects, assignments and task status</p></div><button className="secondary" onClick={logout}>Logout</button></header>
    {error && <p className="error">{error}</p>}
    <section className="panel"><h2>Projects</h2><div className="project-list">{projects.map(p=><button className={selectedProject===String(p.id)?'selected':''} key={p.id} onClick={()=>setSelectedProject(String(p.id))}>{p.name}</button>)}<button className="secondary" onClick={()=>setSelectedProject('all')}>All tasks</button></div>
    <form className="inline-form" onSubmit={createProject}><input placeholder="New project name (Admin)" value={projectName} onChange={e=>setProjectName(e.target.value)} required/><button>Create project</button></form></section>
    <section className="panel"><h2>Tasks</h2><div className="table-wrap"><table><thead><tr><th>Task</th><th>Project</th><th>Assigned to</th><th>Priority</th><th>Due date</th><th>Status</th><th>Action</th></tr></thead><tbody>
    {visibleTasks.map(t=><tr key={t.id}><td><b>{t.title}</b><small>{t.description}</small></td><td>{t.project_name}</td><td>{t.assigned_to_detail?.username}</td><td>{t.priority}</td><td>{new Date(t.due_date).toLocaleString()}</td><td><span className="status">{t.status}</span></td><td>{t.status==='OVERDUE' ? <button onClick={()=>closeTask(t.id)}>Close (Admin)</button> : t.status!=='DONE' && t.status!=='CLOSED' ? <select value={t.status} onChange={e=>updateStatus(t.id,e.target.value)}><option value="TODO">TODO</option><option value="IN_PROGRESS">IN_PROGRESS</option><option value="DONE">DONE</option></select> : '—'}</td></tr>)}
    {!visibleTasks.length && <tr><td colSpan="7">No tasks found.</td></tr>}</tbody></table></div></section>
    <section className="panel"><h2>Create Task (Admin)</h2><form className="task-form" onSubmit={createTask}>
      <label>Project<select value={task.project} onChange={e=>setTask({...task,project:e.target.value})} required><option value="">Select project</option>{projects.map(p=><option key={p.id} value={p.id}>{p.name}</option>)}</select></label>
      <label>Title<input value={task.title} onChange={e=>setTask({...task,title:e.target.value})} required/></label>
      <label>Description<input value={task.description} onChange={e=>setTask({...task,description:e.target.value})}/></label>
      <label>Assign user<select value={task.assigned_to} onChange={e=>setTask({...task,assigned_to:e.target.value})} required><option value="">Select user</option>{users.filter(u=>u.role==='USER').map(u=><option key={u.id} value={u.id}>{u.username}</option>)}</select></label>
      <label>Priority<select value={task.priority} onChange={e=>setTask({...task,priority:e.target.value})}><option>LOW</option><option>MEDIUM</option><option>HIGH</option></select></label>
      <label>Due date<input type="datetime-local" value={task.due_date} onChange={e=>setTask({...task,due_date:e.target.value})} required/></label>
      <button>Create task</button></form></section>
  </main>
}

export default function App() {
  const [loggedIn, setLoggedIn] = useState(!!localStorage.getItem('access'))
  const navigate = useNavigate()
  function logout() { localStorage.clear(); setLoggedIn(false); navigate('/') }
  return <Routes><Route path="*" element={loggedIn ? <Dashboard logout={logout}/> : <Login onLogin={()=>{setLoggedIn(true);navigate('/')}}/>}/></Routes>
}
