import React from 'react';
import {createPortal} from 'react-dom';
import 'katex/dist/katex.min.css';

function ChartDialog({image, onDismiss}) {
  const ref = React.useRef(null);
  const [fit, setFit] = React.useState(false);
  React.useEffect(() => {
    const dialog = ref.current;
    dialog.showModal();
    const old = document.body.style.overflow;
    document.body.style.overflow = 'hidden';
    return () => { document.body.style.overflow = old; dialog.close(); };
  }, []);
  return createPortal(
    <dialog ref={ref} className="figure-dialog" aria-label={image.viewer}
      onCancel={onDismiss} onClick={e => { if(e.target === ref.current) onDismiss(); }}>
      <header>
        <button type="button" onClick={() => setFit(!fit)}>{fit ? 'Actual size' : 'Fit to screen'}</button>
        <button type="button" onClick={onDismiss}>Close</button>
      </header>
      <div className={fit ? 'canvas fitted' : 'canvas'} tabIndex={0} role="region" aria-label={image.alt}>
        <img src={image.src} alt={image.alt} />
      </div>
      <p>{image.alt}</p>
    </dialog>,document.body
  );
}

const Body = React.memo(function Body({html,open}) {
 return <div className="pff" onClick={open} dangerouslySetInnerHTML={{__html:html}}/>;
});

export default function Lesson({html}) {
 const [image,setImage] = React.useState(null);
 const trigger = React.useRef(null);
 const open = React.useCallback(event=>{
   const button=event.target.closest('button.plot,button.capture');
   if(!button)return;
   trigger.current=button;
   const img=button.querySelector('img');
   setImage({src:img.src,alt:img.alt,viewer:button.classList.contains('plot')?'Chart viewer':'Screenshot viewer'});
 },[]);
 function dismiss(){
   setImage(null);
   requestAnimationFrame(()=>trigger.current?.focus({preventScroll:true}));
 }
 return <><Body html={html} open={open}/>{image && <ChartDialog image={image} onDismiss={dismiss}/>}</>;
}
