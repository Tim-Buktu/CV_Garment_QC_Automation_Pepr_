import React, { useRef, useState, useEffect } from 'react';
import './App.css';

function App() {
  const canvasRef = useRef(null);
  const [imageFile, setImageFile] = useState(null);
  const [imageUrl, setImageUrl] = useState('');
  const [scale, setScale] = useState(null);
  const [markerPts, setMarkerPts] = useState([]);
  const [clicks, setClicks] = useState([]);
  const [measures, setMeasures] = useState([]);

  // Upload image and calibrate
  const handleUpload = async e => {
    const file = e.target.files[0];
    if (!file) return;
    setImageFile(file);
    const url = URL.createObjectURL(file);
    setImageUrl(url);
    setScale(null);
    setMarkerPts([]);
    setMeasures([]);
    setClicks([]);
    // Send to backend
    const form = new FormData(); form.append('image', file);
    const res = await fetch('/detect_marker', {method:'POST', body:form});
    const data = await res.json();
    if (data.px_per_cm) {
      setScale(data.px_per_cm);
      setMarkerPts(data.corners);
    } else {
      alert(data.error || 'Marker not found');
    }
  };

  // Handle canvas clicks
  const handleClick = e => {
    if (!scale) return alert('Calibrate marker first');
    const rect = canvasRef.current.getBoundingClientRect();
    const canvas = canvasRef.current;

    // faktor skala: resolusi internal dibagi ukuran tampilan
    const scaleX = canvas.width  / rect.width;
    const scaleY = canvas.height / rect.height;

    // klik (display) → koordinat internal canvas
    const x = (e.clientX - rect.left) * scaleX;
    const y = (e.clientY - rect.top)  * scaleY;

    const pts = [...clicks, {x,y}];
    setClicks(pts);
    if (pts.length === 2) {
      const label = prompt('Label pengukuran:');
      const dx = pts[1].x-pts[0].x, dy = pts[1].y-pts[0].y;
      const px = Math.hypot(dx,dy);
      const cm = (px/scale).toFixed(2);
      setMeasures([...measures, {p1:pts[0], p2:pts[1], label, px:px.toFixed(1), cm}]);
      setClicks([]);
    }
  };

  // Draw
  useEffect(() => {
    const ctx = canvasRef.current.getContext('2d');
    const img = new Image();
    if (!imageUrl) return ctx.clearRect(0,0,300,150);
    img.src = imageUrl;
    img.onload = () => {
      canvasRef.current.width = img.width;
      canvasRef.current.height = img.height;
      ctx.drawImage(img,0,0);
      // marker overlay
      if (markerPts.length) {
        ctx.strokeStyle='#00ff00'; ctx.lineWidth=2;
        ctx.beginPath(); ctx.moveTo(...markerPts[0]);
        markerPts.forEach(pt=> ctx.lineTo(pt[0],pt[1]));
        ctx.closePath(); ctx.stroke();
      }
      // measurements
      measures.forEach(m=>{
        ctx.strokeStyle='#ff00ff'; ctx.lineWidth=3;
        ctx.beginPath(); ctx.moveTo(m.p1.x,m.p1.y); ctx.lineTo(m.p2.x,m.p2.y); ctx.stroke();
        const mx=(m.p1.x+m.p2.x)/2, my=(m.p1.y+m.p2.y)/2;
        ctx.font='16px Arial'; ctx.lineWidth=4; ctx.strokeStyle='black';
        ctx.strokeText(`${m.label}: ${m.cm}cm`, mx+5, my-5);
        ctx.fillStyle='white'; ctx.fillText(`${m.label}: ${m.cm}cm`, mx+5, my-5);
      });
      // click dots
      clicks.forEach(p=>{ctx.fillStyle='red';ctx.beginPath();ctx.arc(p.x,p.y,5,0,2*Math.PI);ctx.fill();});
    };
  }, [imageUrl, markerPts, measures, clicks]);

  return (
    <div className="App">
      <h1>Pengukuran Manual dengan ArUco</h1>
      <input type="file" accept="image/*" onChange={handleUpload}/>
      {scale && <p>Kalibrasi berhasil: {scale.toFixed(2)} px/cm</p>}
      <canvas onClick={handleClick} ref={canvasRef} className="canvas"/>
      {measures.length>0 && <ul>{measures.map((m,i)=><li key={i}>{m.label}: {m.cm} cm ({m.px}px)</li>)}</ul>}
    </div>
  );
}
export default App;