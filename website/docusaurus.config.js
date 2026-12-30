const baseUrl = process.env.BASE_URL || '/';
module.exports = {
 title: 'Python for Finance', tagline: 'Learn Python through financial questions',
 url: process.env.SITE_URL || 'http://127.0.0.1:8154', baseUrl, trailingSlash: true,
 onBrokenLinks: 'throw',
 presets: [['classic', {blog: false, pages:false, docs: {
   routeBasePath: '/', sidebarPath: require.resolve('./sidebars.json'), showLastUpdateTime:false,
 }, theme:{customCss:require.resolve('./src/css/custom.css')}}]],
 themeConfig:{
  footer: {style:'dark',links:[]},
  navbar: {title:'Hexus Tech  /  Python for Finance', items:[
    {to:'/getting-started/',label:'Get started',position:'right'},
    {to:'/projects/',label:'Projects & cases',position:'right'},
    {to:'/glossary/',label:'Glossary',position:'right'}
  ]},
  colorMode:{respectPrefersColorScheme:true},
  docs:{sidebar:{hideable:true, autoCollapseCategories:true}}
 }
};
