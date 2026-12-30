import React from 'react';
import channels from '../../social.json';

export default function Footer(){
 return <footer className="book-footer">
   <div><a href="https://hexus.tech/">Hexus Tech</a> · Python for Finance</div>
   <nav aria-label="Follow Hexus Tech">
    {channels.map(({id,title,url,svg})=>{
      const icon=<span aria-hidden="true" dangerouslySetInnerHTML={{__html:svg}}/>;
      const label=url?title:title+' · Coming soon';
      return url?<a key={id} href={url} title={label} aria-label={label} target="_blank" rel="noopener noreferrer">{icon}</a>:
        <span key={id} role="img" aria-disabled="true" aria-label={label} title={label}>{icon}</span>;
    })}
   </nav>
 </footer>;
}
