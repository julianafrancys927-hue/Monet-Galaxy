import streamlit as st
import streamlit.components.v1 as components
import json

st.set_page_config(page_title="Monet Galaxy v13.5", layout="wide", initial_sidebar_state="collapsed")
st.markdown("<style>.stApp { background-color: #000; } header, footer {visibility: hidden;}</style>", unsafe_allow_html=True)

def render_v13_5():
    archive_logs = [
        {
            "id": 0, "title": "WATER LILIES · 浮光", "date": "19:20 JUN",
            "desc": "池塘边的粒子呈水平波动。莫奈曾说：'我唯一的愿望是更近地抓取那难以捕捉的自然。'",
            "color": "#7FA3B3", "type": "pond"
        },
        {
            "id": 1, "title": "SUNRISE · 破晓", "date": "05:45 MAY",
            "desc": "橙红色的粒子在深蓝背景中垂直拉伸，如同倒映在水中的日影。色彩是这一刻的灵魂。",
            "color": "#E67E22", "type": "sunrise"
        }
    ]
    logs_json = json.dumps(archive_logs)

    # 修复了 f-string 的转义问题，确保代码可直接运行
    html_code = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <link href="https://fonts.googleapis.com/css2?family=Cinzel:wght@400;700&family=Noto+Serif+SC:wght@200&display=swap" rel="stylesheet">
        <style>
            body {{ margin: 0; overflow: hidden; background: #000; font-family: 'Noto Serif SC', serif; color: white; }}
            #ui-layer {{ position: absolute; top: 30px; width: 100%; text-align: center; z-index: 100; pointer-events: none; }}
            h1 {{ font-family: 'Cinzel', serif; letter-spacing: 12px; font-size: 18px; margin: 0; color: rgba(255,255,255,0.7); }}
            #gate {{ position: fixed; top: 0; left: 0; width: 100%; height: 100%; background: #000; z-index: 2000; display: flex; justify-content: center; align-items: center; transition: 1.5s; }}
            #gate-btn {{ background: none; border: 1px solid #333; color: #888; padding: 12px 30px; letter-spacing: 5px; cursor: pointer; }}
            #log-panel {{ position: fixed; top: 0; right: -500px; width: 420px; height: 100vh; background: rgba(5,5,8,0.92); backdrop-filter: blur(25px); border-left: 1px solid rgba(255,255,255,0.03); z-index: 1000; transition: 0.8s cubic-bezier(0.16, 1, 0.3, 1); padding: 80px 40px; }}
            #log-panel.active {{ right: 0; }}
            .log-title {{ font-size: 22px; margin: 15px 0; letter-spacing: 2px; }}
            .log-desc {{ font-size: 13px; line-height: 2.4; color: #888; }}
        </style>
    </head>
    <body>
        <div id="gate"><button id="gate-btn" onclick="openGate()">UNFOLD THE GALAXY</button></div>
        <audio id="bgm" loop><source src="https://assets.mixkit.co/music/preview/mixkit-ethereal-dream-159.mp3"></audio>

        <div id="ui-layer">
            <h1>MONET'S MEMORY GALAXY</h1>
            <p style="font-size:8px; color:#444; letter-spacing:4px; margin-top:8px;">STARRY SKY ENHANCED // v13.5</p>
        </div>

        <div id="log-panel">
            <div style="cursor:pointer; opacity:0.3; font-size:12px; margin-bottom:30px;" onclick="hideLog()">CLOSE / 返回</div>
            <div id="p-date" style="font-size:10px; color:#555; letter-spacing:3px;"></div>
            <div id="p-title" class="log-title"></div>
            <p id="p-desc" class="log-desc"></p>
        </div>

        <script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
        <script>
            let scene, camera, renderer, world, starSystem;
            let isStarted = false;
            const orbs = [];
            const logs = {logs_json};

            function openGate() {{
                document.getElementById('bgm').play().catch(()=>{{}});
                document.getElementById('gate').style.opacity = '0';
                setTimeout(() => document.getElementById('gate').remove(), 1500);
                isStarted = true;
            }}

            function init() {{
                scene = new THREE.Scene();
                camera = new THREE.PerspectiveCamera(50, window.innerWidth/window.innerHeight, 0.1, 3000);
                camera.position.z = 25;

                renderer = new THREE.WebGLRenderer({{ antialias: true, alpha: true }});
                renderer.setSize(window.innerWidth, window.innerHeight);
                renderer.setPixelRatio(window.devicePixelRatio);
                document.body.appendChild(renderer.domElement);

                // --- 1. 璀璨星空背景 (核心修改点) ---
                const starGeo = new THREE.BufferGeometry();
                const starPositions = [];
                const starColors = [];
                // 增加星数到 40,000
                for(let i=0; i<40000; i++) {{
                    const x = (Math.random() - 0.5) * 1500;
                    const y = (Math.random() - 0.5) * 1500;
                    const z = (Math.random() - 0.5) * 1500;
                    starPositions.push(x, y, z);
                    
                    // 莫奈蓝紫调星光
                    const color = new THREE.Color();
                    const hue = 0.6 + Math.random() * 0.1; // 蓝紫区间
                    color.setHSL(hue, 0.4, 0.5 + Math.random() * 0.5);
                    starColors.push(color.r, color.g, color.b);
                }}
                starGeo.setAttribute('position', new THREE.Float32BufferAttribute(starPositions, 3));
                starGeo.setAttribute('color', new THREE.Float32BufferAttribute(starColors, 3));
                
                const starMat = new THREE.PointsMaterial({{
                    size: 0.6,
                    vertexColors: true,
                    transparent: true,
                    opacity: 0.8,
                    blending: THREE.AdditiveBlending
                }});
                starSystem = new THREE.Points(starGeo, starMat);
                scene.add(starSystem);

                // --- 2. 莫奈主体星云 ---
                world = new THREE.Group();
                logs.forEach((data, i) => {{
                    const nebula = createMonetNebula(data);
                    nebula.position.x = (i - 0.5) * 20;
                    world.add(nebula);
                    orbs.push(nebula);
                }});
                scene.add(world);

                animate();
            }}

            function createMonetNebula(data) {{
                const group = new THREE.Group();
                const count = 35000;
                const pos = [], colors = [];
                const baseColor = new THREE.Color(data.color);

                for(let i=0; i<count; i++) {{
                    let x, y, z;
                    if(data.type === 'pond') {{
                        const angle = Math.random() * Math.PI * 2;
                        const r = Math.pow(Math.random(), 0.6) * 5;
                        x = r * Math.cos(angle) * 1.5;
                        y = (Math.random() - 0.5) * 1.2 + Math.sin(x * 0.5) * 0.5;
                        z = r * Math.sin(angle) * 0.8;
                    }} else {{
                        const h = (Math.random() - 0.3) * 8;
                        const r = (1 - (h/8)) * 2.5 * Math.random();
                        const angle = Math.random() * Math.PI * 2;
                        x = Math.cos(angle) * r;
                        y = h;
                        z = Math.sin(angle) * r;
                    }}
                    pos.push(x, y, z);
                    const c = baseColor.clone();
                    c.offsetHSL(Math.random() * 0.1 - 0.05, 0.1, Math.random() * 0.2);
                    colors.push(c.r, c.g, c.b);
                }}

                const geo = new THREE.BufferGeometry();
                geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
                geo.setAttribute('color', new THREE.Float32BufferAttribute(colors, 3));
                const mat = new THREE.PointsMaterial({{ 
                    size: 0.07, vertexColors: true, transparent: true, opacity: 0.7, 
                    blending: THREE.AdditiveBlending, depthWrite: false 
                }});
                const points = new THREE.Points(geo, mat);
                group.add(points);
                group.userData = data;
                return group;
            }}

            // 交互：让背景“可动”
            let isDrag = false, targetX = 0, currentX = 0, lastX = 0;
            const ray = new THREE.Raycaster(), mouse = new THREE.Vector2();

            window.addEventListener('mousedown', e => {{ isDrag = true; lastX = e.clientX; }});
            window.addEventListener('mouseup', () => isDrag = false);
            window.addEventListener('mousemove', e => {{
                if(isDrag) {{ 
                    targetX += (e.clientX - lastX) * 0.02; 
                    lastX = e.clientX; 
                }}
                mouse.x = (e.clientX/window.innerWidth)*2-1;
                mouse.y = -(e.clientY/window.innerHeight)*2+1;
            }});

            window.addEventListener('click', () => {{
                if(Math.abs(targetX - currentX) > 0.1) return;
                ray.setFromCamera(mouse, camera);
                const hits = ray.intersectObjects(orbs, true);
                if(hits.length > 0) showLog(hits[0].object.parent.userData);
            }});

            function showLog(d) {{
                document.getElementById('p-title').innerText = d.title;
                document.getElementById('p-date').innerText = d.date;
                document.getElementById('p-desc').innerText = d.desc;
                document.getElementById('log-panel').classList.add('active');
            }}
            window.hideLog = () => document.getElementById('log-panel').classList.remove('active');

            function animate() {{
                requestAnimationFrame(animate);
                const time = Date.now() * 0.0005;

                // 核心：让星空可动。旋转 + 随鼠标位移产生视差
                starSystem.rotation.y += 0.0002;
                starSystem.position.x = currentX * 0.5; // 视差位移

                currentX += (targetX - currentX) * 0.08;
                world.position.x = currentX;

                orbs.forEach(orb => {{
                    orb.rotation.y += 0.003;
                    const p = orb.children[0].geometry.attributes.position.array;
                    for(let j=0; j<p.length; j+=3) {{
                        p[j+1] += Math.sin(time + p[j]) * 0.002;
                    }}
                    orb.children[0].geometry.attributes.position.needsUpdate = true;
                }});

                renderer.render(scene, camera);
            }}

            init();
        </script>
    </body>
    </html>
    """
    components.html(html_code, height=850)

render_v13_5()