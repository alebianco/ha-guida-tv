var z=globalThis,V=z.ShadowRoot&&(z.ShadyCSS===void 0||z.ShadyCSS.nativeShadow)&&"adoptedStyleSheets"in Document.prototype&&"replace"in CSSStyleSheet.prototype,K=Symbol(),ut=new WeakMap,P=class{constructor(t,e,r){if(this._$cssResult$=!0,r!==K)throw Error("CSSResult is not constructable. Use `unsafeCSS` or `css` instead.");this.cssText=t,this.t=e}get styleSheet(){let t=this.o,e=this.t;if(V&&t===void 0){let r=e!==void 0&&e.length===1;r&&(t=ut.get(e)),t===void 0&&((this.o=t=new CSSStyleSheet).replaceSync(this.cssText),r&&ut.set(e,t))}return t}toString(){return this.cssText}},mt=o=>new P(typeof o=="string"?o:o+"",void 0,K),v=(o,...t)=>{let e=o.length===1?o[0]:t.reduce((r,i,n)=>r+(s=>{if(s._$cssResult$===!0)return s.cssText;if(typeof s=="number")return s;throw Error("Value passed to 'css' function must be a 'css' function result: "+s+". Use 'unsafeCSS' to pass non-literal values, but take care to ensure page security.")})(i)+o[n+1],o[0]);return new P(e,o,K)},ft=(o,t)=>{if(V)o.adoptedStyleSheets=t.map(e=>e instanceof CSSStyleSheet?e:e.styleSheet);else for(let e of t){let r=document.createElement("style"),i=z.litNonce;i!==void 0&&r.setAttribute("nonce",i),r.textContent=e.cssText,o.appendChild(r)}},q=V?o=>o:o=>o instanceof CSSStyleSheet?(t=>{let e="";for(let r of t.cssRules)e+=r.cssText;return mt(e)})(o):o;var{is:Kt,defineProperty:qt,getOwnPropertyDescriptor:Zt,getOwnPropertyNames:Jt,getOwnPropertySymbols:Yt,getPrototypeOf:Xt}=Object,j=globalThis,yt=j.trustedTypes,Qt=yt?yt.emptyScript:"",te=j.reactiveElementPolyfillSupport,R=(o,t)=>o,Z={toAttribute(o,t){switch(t){case Boolean:o=o?Qt:null;break;case Object:case Array:o=o==null?o:JSON.stringify(o)}return o},fromAttribute(o,t){let e=o;switch(t){case Boolean:e=o!==null;break;case Number:e=o===null?null:Number(o);break;case Object:case Array:try{e=JSON.parse(o)}catch{e=null}}return e}},$t=(o,t)=>!Kt(o,t),_t={attribute:!0,type:String,converter:Z,reflect:!1,useDefault:!1,hasChanged:$t};Symbol.metadata??=Symbol("metadata"),j.litPropertyMetadata??=new WeakMap;var f=class extends HTMLElement{static addInitializer(t){this._$Ei(),(this.l??=[]).push(t)}static get observedAttributes(){return this.finalize(),this._$Eh&&[...this._$Eh.keys()]}static createProperty(t,e=_t){if(e.state&&(e.attribute=!1),this._$Ei(),this.prototype.hasOwnProperty(t)&&((e=Object.create(e)).wrapped=!0),this.elementProperties.set(t,e),!e.noAccessor){let r=Symbol(),i=this.getPropertyDescriptor(t,r,e);i!==void 0&&qt(this.prototype,t,i)}}static getPropertyDescriptor(t,e,r){let{get:i,set:n}=Zt(this.prototype,t)??{get(){return this[e]},set(s){this[e]=s}};return{get:i,set(s){let l=i?.call(this);n?.call(this,s),this.requestUpdate(t,l,r)},configurable:!0,enumerable:!0}}static getPropertyOptions(t){return this.elementProperties.get(t)??_t}static _$Ei(){if(this.hasOwnProperty(R("elementProperties")))return;let t=Xt(this);t.finalize(),t.l!==void 0&&(this.l=[...t.l]),this.elementProperties=new Map(t.elementProperties)}static finalize(){if(this.hasOwnProperty(R("finalized")))return;if(this.finalized=!0,this._$Ei(),this.hasOwnProperty(R("properties"))){let e=this.properties,r=[...Jt(e),...Yt(e)];for(let i of r)this.createProperty(i,e[i])}let t=this[Symbol.metadata];if(t!==null){let e=litPropertyMetadata.get(t);if(e!==void 0)for(let[r,i]of e)this.elementProperties.set(r,i)}this._$Eh=new Map;for(let[e,r]of this.elementProperties){let i=this._$Eu(e,r);i!==void 0&&this._$Eh.set(i,e)}this.elementStyles=this.finalizeStyles(this.styles)}static finalizeStyles(t){let e=[];if(Array.isArray(t)){let r=new Set(t.flat(1/0).reverse());for(let i of r)e.unshift(q(i))}else t!==void 0&&e.push(q(t));return e}static _$Eu(t,e){let r=e.attribute;return r===!1?void 0:typeof r=="string"?r:typeof t=="string"?t.toLowerCase():void 0}constructor(){super(),this._$Ep=void 0,this.isUpdatePending=!1,this.hasUpdated=!1,this._$Em=null,this._$Ev()}_$Ev(){this._$ES=new Promise(t=>this.enableUpdating=t),this._$AL=new Map,this._$E_(),this.requestUpdate(),this.constructor.l?.forEach(t=>t(this))}addController(t){(this._$EO??=new Set).add(t),this.renderRoot!==void 0&&this.isConnected&&t.hostConnected?.()}removeController(t){this._$EO?.delete(t)}_$E_(){let t=new Map,e=this.constructor.elementProperties;for(let r of e.keys())this.hasOwnProperty(r)&&(t.set(r,this[r]),delete this[r]);t.size>0&&(this._$Ep=t)}createRenderRoot(){let t=this.shadowRoot??this.attachShadow(this.constructor.shadowRootOptions);return ft(t,this.constructor.elementStyles),t}connectedCallback(){this.renderRoot??=this.createRenderRoot(),this.enableUpdating(!0),this._$EO?.forEach(t=>t.hostConnected?.())}enableUpdating(t){}disconnectedCallback(){this._$EO?.forEach(t=>t.hostDisconnected?.())}attributeChangedCallback(t,e,r){this._$AK(t,r)}_$ET(t,e){let r=this.constructor.elementProperties.get(t),i=this.constructor._$Eu(t,r);if(i!==void 0&&r.reflect===!0){let n=(r.converter?.toAttribute!==void 0?r.converter:Z).toAttribute(e,r.type);this._$Em=t,n==null?this.removeAttribute(i):this.setAttribute(i,n),this._$Em=null}}_$AK(t,e){let r=this.constructor,i=r._$Eh.get(t);if(i!==void 0&&this._$Em!==i){let n=r.getPropertyOptions(i),s=typeof n.converter=="function"?{fromAttribute:n.converter}:n.converter?.fromAttribute!==void 0?n.converter:Z;this._$Em=i;let l=s.fromAttribute(e,n.type);this[i]=l??this._$Ej?.get(i)??l,this._$Em=null}}requestUpdate(t,e,r,i=!1,n){if(t!==void 0){let s=this.constructor;if(i===!1&&(n=this[t]),r??=s.getPropertyOptions(t),!((r.hasChanged??$t)(n,e)||r.useDefault&&r.reflect&&n===this._$Ej?.get(t)&&!this.hasAttribute(s._$Eu(t,r))))return;this.C(t,e,r)}this.isUpdatePending===!1&&(this._$ES=this._$EP())}C(t,e,{useDefault:r,reflect:i,wrapped:n},s){r&&!(this._$Ej??=new Map).has(t)&&(this._$Ej.set(t,s??e??this[t]),n!==!0||s!==void 0)||(this._$AL.has(t)||(this.hasUpdated||r||(e=void 0),this._$AL.set(t,e)),i===!0&&this._$Em!==t&&(this._$Eq??=new Set).add(t))}async _$EP(){this.isUpdatePending=!0;try{await this._$ES}catch(e){Promise.reject(e)}let t=this.scheduleUpdate();return t!=null&&await t,!this.isUpdatePending}scheduleUpdate(){return this.performUpdate()}performUpdate(){if(!this.isUpdatePending)return;if(!this.hasUpdated){if(this.renderRoot??=this.createRenderRoot(),this._$Ep){for(let[i,n]of this._$Ep)this[i]=n;this._$Ep=void 0}let r=this.constructor.elementProperties;if(r.size>0)for(let[i,n]of r){let{wrapped:s}=n,l=this[i];s!==!0||this._$AL.has(i)||l===void 0||this.C(i,void 0,n,l)}}let t=!1,e=this._$AL;try{t=this.shouldUpdate(e),t?(this.willUpdate(e),this._$EO?.forEach(r=>r.hostUpdate?.()),this.update(e)):this._$EM()}catch(r){throw t=!1,this._$EM(),r}t&&this._$AE(e)}willUpdate(t){}_$AE(t){this._$EO?.forEach(e=>e.hostUpdated?.()),this.hasUpdated||(this.hasUpdated=!0,this.firstUpdated(t)),this.updated(t)}_$EM(){this._$AL=new Map,this.isUpdatePending=!1}get updateComplete(){return this.getUpdateComplete()}getUpdateComplete(){return this._$ES}shouldUpdate(t){return!0}update(t){this._$Eq&&=this._$Eq.forEach(e=>this._$ET(e,this[e])),this._$EM()}updated(t){}firstUpdated(t){}};f.elementStyles=[],f.shadowRootOptions={mode:"open"},f[R("elementProperties")]=new Map,f[R("finalized")]=new Map,te?.({ReactiveElement:f}),(j.reactiveElementVersions??=[]).push("2.1.2");var ot=globalThis,wt=o=>o,F=ot.trustedTypes,vt=F?F.createPolicy("lit-html",{createHTML:o=>o}):void 0,Dt="$lit$",_=`lit$${Math.random().toFixed(9).slice(2)}$`,Et="?"+_,ee=`<${Et}>`,C=document,O=()=>C.createComment(""),M=o=>o===null||typeof o!="object"&&typeof o!="function",rt=Array.isArray,oe=o=>rt(o)||typeof o?.[Symbol.iterator]=="function",J=`[ 	
\f\r]`,N=/<(?:(!--|\/[^a-zA-Z])|(\/?[a-zA-Z][^>\s]*)|(\/?$))/g,bt=/-->/g,xt=/>/g,b=RegExp(`>|${J}(?:([^\\s"'>=/]+)(${J}*=${J}*(?:[^ 	
\f\r"'\`<>=]|("|')|))|$)`,"g"),Ct=/'/g,At=/"/g,kt=/^(?:script|style|textarea|title)$/i,it=o=>(t,...e)=>({_$litType$:o,strings:t,values:e}),d=it(1),we=it(2),ve=it(3),A=Symbol.for("lit-noChange"),c=Symbol.for("lit-nothing"),St=new WeakMap,x=C.createTreeWalker(C,129);function Tt(o,t){if(!rt(o)||!o.hasOwnProperty("raw"))throw Error("invalid template strings array");return vt!==void 0?vt.createHTML(t):t}var re=(o,t)=>{let e=o.length-1,r=[],i,n=t===2?"<svg>":t===3?"<math>":"",s=N;for(let l=0;l<e;l++){let a=o[l],p,u,h=-1,m=0;for(;m<a.length&&(s.lastIndex=m,u=s.exec(a),u!==null);)m=s.lastIndex,s===N?u[1]==="!--"?s=bt:u[1]!==void 0?s=xt:u[2]!==void 0?(kt.test(u[2])&&(i=RegExp("</"+u[2],"g")),s=b):u[3]!==void 0&&(s=b):s===b?u[0]===">"?(s=i??N,h=-1):u[1]===void 0?h=-2:(h=s.lastIndex-u[2].length,p=u[1],s=u[3]===void 0?b:u[3]==='"'?At:Ct):s===At||s===Ct?s=b:s===bt||s===xt?s=N:(s=b,i=void 0);let y=s===b&&o[l+1].startsWith("/>")?" ":"";n+=s===N?a+ee:h>=0?(r.push(p),a.slice(0,h)+Dt+a.slice(h)+_+y):a+_+(h===-2?l:y)}return[Tt(o,n+(o[e]||"<?>")+(t===2?"</svg>":t===3?"</math>":"")),r]},U=class o{constructor({strings:t,_$litType$:e},r){let i;this.parts=[];let n=0,s=0,l=t.length-1,a=this.parts,[p,u]=re(t,e);if(this.el=o.createElement(p,r),x.currentNode=this.el.content,e===2||e===3){let h=this.el.content.firstChild;h.replaceWith(...h.childNodes)}for(;(i=x.nextNode())!==null&&a.length<l;){if(i.nodeType===1){if(i.hasAttributes())for(let h of i.getAttributeNames())if(h.endsWith(Dt)){let m=u[s++],y=i.getAttribute(h).split(_),L=/([.?@])?(.*)/.exec(m);a.push({type:1,index:n,name:L[2],strings:y,ctor:L[1]==="."?X:L[1]==="?"?Q:L[1]==="@"?tt:D}),i.removeAttribute(h)}else h.startsWith(_)&&(a.push({type:6,index:n}),i.removeAttribute(h));if(kt.test(i.tagName)){let h=i.textContent.split(_),m=h.length-1;if(m>0){i.textContent=F?F.emptyScript:"";for(let y=0;y<m;y++)i.append(h[y],O()),x.nextNode(),a.push({type:2,index:++n});i.append(h[m],O())}}}else if(i.nodeType===8)if(i.data===Et)a.push({type:2,index:n});else{let h=-1;for(;(h=i.data.indexOf(_,h+1))!==-1;)a.push({type:7,index:n}),h+=_.length-1}n++}}static createElement(t,e){let r=C.createElement("template");return r.innerHTML=t,r}};function S(o,t,e=o,r){if(t===A)return t;let i=r!==void 0?e._$Co?.[r]:e._$Cl,n=M(t)?void 0:t._$litDirective$;return i?.constructor!==n&&(i?._$AO?.(!1),n===void 0?i=void 0:(i=new n(o),i._$AT(o,e,r)),r!==void 0?(e._$Co??=[])[r]=i:e._$Cl=i),i!==void 0&&(t=S(o,i._$AS(o,t.values),i,r)),t}var Y=class{constructor(t,e){this._$AV=[],this._$AN=void 0,this._$AD=t,this._$AM=e}get parentNode(){return this._$AM.parentNode}get _$AU(){return this._$AM._$AU}u(t){let{el:{content:e},parts:r}=this._$AD,i=(t?.creationScope??C).importNode(e,!0);x.currentNode=i;let n=x.nextNode(),s=0,l=0,a=r[0];for(;a!==void 0;){if(s===a.index){let p;a.type===2?p=new H(n,n.nextSibling,this,t):a.type===1?p=new a.ctor(n,a.name,a.strings,this,t):a.type===6&&(p=new et(n,this,t)),this._$AV.push(p),a=r[++l]}s!==a?.index&&(n=x.nextNode(),s++)}return x.currentNode=C,i}p(t){let e=0;for(let r of this._$AV)r!==void 0&&(r.strings!==void 0?(r._$AI(t,r,e),e+=r.strings.length-2):r._$AI(t[e])),e++}},H=class o{get _$AU(){return this._$AM?._$AU??this._$Cv}constructor(t,e,r,i){this.type=2,this._$AH=c,this._$AN=void 0,this._$AA=t,this._$AB=e,this._$AM=r,this.options=i,this._$Cv=i?.isConnected??!0}get parentNode(){let t=this._$AA.parentNode,e=this._$AM;return e!==void 0&&t?.nodeType===11&&(t=e.parentNode),t}get startNode(){return this._$AA}get endNode(){return this._$AB}_$AI(t,e=this){t=S(this,t,e),M(t)?t===c||t==null||t===""?(this._$AH!==c&&this._$AR(),this._$AH=c):t!==this._$AH&&t!==A&&this._(t):t._$litType$!==void 0?this.$(t):t.nodeType!==void 0?this.T(t):oe(t)?this.k(t):this._(t)}O(t){return this._$AA.parentNode.insertBefore(t,this._$AB)}T(t){this._$AH!==t&&(this._$AR(),this._$AH=this.O(t))}_(t){this._$AH!==c&&M(this._$AH)?this._$AA.nextSibling.data=t:this.T(C.createTextNode(t)),this._$AH=t}$(t){let{values:e,_$litType$:r}=t,i=typeof r=="number"?this._$AC(t):(r.el===void 0&&(r.el=U.createElement(Tt(r.h,r.h[0]),this.options)),r);if(this._$AH?._$AD===i)this._$AH.p(e);else{let n=new Y(i,this),s=n.u(this.options);n.p(e),this.T(s),this._$AH=n}}_$AC(t){let e=St.get(t.strings);return e===void 0&&St.set(t.strings,e=new U(t)),e}k(t){rt(this._$AH)||(this._$AH=[],this._$AR());let e=this._$AH,r,i=0;for(let n of t)i===e.length?e.push(r=new o(this.O(O()),this.O(O()),this,this.options)):r=e[i],r._$AI(n),i++;i<e.length&&(this._$AR(r&&r._$AB.nextSibling,i),e.length=i)}_$AR(t=this._$AA.nextSibling,e){for(this._$AP?.(!1,!0,e);t!==this._$AB;){let r=wt(t).nextSibling;wt(t).remove(),t=r}}setConnected(t){this._$AM===void 0&&(this._$Cv=t,this._$AP?.(t))}},D=class{get tagName(){return this.element.tagName}get _$AU(){return this._$AM._$AU}constructor(t,e,r,i,n){this.type=1,this._$AH=c,this._$AN=void 0,this.element=t,this.name=e,this._$AM=i,this.options=n,r.length>2||r[0]!==""||r[1]!==""?(this._$AH=Array(r.length-1).fill(new String),this.strings=r):this._$AH=c}_$AI(t,e=this,r,i){let n=this.strings,s=!1;if(n===void 0)t=S(this,t,e,0),s=!M(t)||t!==this._$AH&&t!==A,s&&(this._$AH=t);else{let l=t,a,p;for(t=n[0],a=0;a<n.length-1;a++)p=S(this,l[r+a],e,a),p===A&&(p=this._$AH[a]),s||=!M(p)||p!==this._$AH[a],p===c?t=c:t!==c&&(t+=(p??"")+n[a+1]),this._$AH[a]=p}s&&!i&&this.j(t)}j(t){t===c?this.element.removeAttribute(this.name):this.element.setAttribute(this.name,t??"")}},X=class extends D{constructor(){super(...arguments),this.type=3}j(t){this.element[this.name]=t===c?void 0:t}},Q=class extends D{constructor(){super(...arguments),this.type=4}j(t){this.element.toggleAttribute(this.name,!!t&&t!==c)}},tt=class extends D{constructor(t,e,r,i,n){super(t,e,r,i,n),this.type=5}_$AI(t,e=this){if((t=S(this,t,e,0)??c)===A)return;let r=this._$AH,i=t===c&&r!==c||t.capture!==r.capture||t.once!==r.once||t.passive!==r.passive,n=t!==c&&(r===c||i);i&&this.element.removeEventListener(this.name,this,r),n&&this.element.addEventListener(this.name,this,t),this._$AH=t}handleEvent(t){typeof this._$AH=="function"?this._$AH.call(this.options?.host??this.element,t):this._$AH.handleEvent(t)}},et=class{constructor(t,e,r){this.element=t,this.type=6,this._$AN=void 0,this._$AM=e,this.options=r}get _$AU(){return this._$AM._$AU}_$AI(t){S(this,t)}};var ie=ot.litHtmlPolyfillSupport;ie?.(U,H),(ot.litHtmlVersions??=[]).push("3.3.3");var Pt=(o,t,e)=>{let r=e?.renderBefore??t,i=r._$litPart$;if(i===void 0){let n=e?.renderBefore??null;r._$litPart$=i=new H(t.insertBefore(O(),n),n,void 0,e??{})}return i._$AI(o),i};var nt=globalThis,$=class extends f{constructor(){super(...arguments),this.renderOptions={host:this},this._$Do=void 0}createRenderRoot(){let t=super.createRenderRoot();return this.renderOptions.renderBefore??=t.firstChild,t}update(t){let e=this.render();this.hasUpdated||(this.renderOptions.isConnected=this.isConnected),super.update(t),this._$Do=Pt(e,this.renderRoot,this.renderOptions)}connectedCallback(){super.connectedCallback(),this._$Do?.setConnected(!0)}disconnectedCallback(){super.disconnectedCallback(),this._$Do?.setConnected(!1)}render(){return A}};$._$litElement$=!0,$.finalized=!0,nt.litElementHydrateSupport?.({LitElement:$});var ne=nt.litElementPolyfillSupport;ne?.({LitElement:$});(nt.litElementVersions??=[]).push("4.2.2");var I=["now","today","tomorrow"];function st(o){if(o.default_view&&!I.includes(o.default_view))throw new Error(`default_view must be one of ${I.join(", ")}`);let t=o.height;if(t===void 0)return o;let e;if(typeof t=="number"&&t>0)e=`${t}px`;else if(typeof t=="string"&&t.trim()&&!/[;{}]/.test(t))e=t.trim();else throw new Error("height must be a CSS length, like 600px or calc(100vh - 160px)");return{...o,height:e}}var se={en:{followed_player:["Followed player","Its channel comes first in Now and opens Today."],default_view:["Default view","The tab the card opens on."],height:["Height","A CSS length, like 600px or calc(100vh - 150px): the tabs stay put and the lists scroll. Empty: the card grows with its rows."],views:{now:"Now",today:"Today",tomorrow:"Tomorrow"}},it:{followed_player:["Lettore seguito","Il suo canale viene primo in Ora e apre Oggi."],default_view:["Vista iniziale","La scheda con cui si apre la card."],height:["Altezza","Una misura CSS, come 600px o calc(100vh - 150px): le schede restano ferme e gli elenchi scorrono. Vuota: la card cresce con le righe."],views:{now:"Ora",today:"Oggi",tomorrow:"Domani"}}};function Rt(o){let t=se[o.startsWith("it")?"it":"en"];return{schema:[{name:"followed_player",selector:{entity:{filter:[{domain:"media_player"},{domain:"sensor",integration:"guida_tv"}]}}},{name:"default_view",selector:{select:{mode:"dropdown",options:I.map(r=>({value:r,label:t.views[r]}))}}},{name:"height",selector:{text:{}}}],computeLabel:r=>t[r.name][0],computeHelper:r=>t[r.name][1],assertConfig:r=>{st(r)}}}function B(o,t,e){let r=e.getTime(),i=o.filter(a=>a.channel_id===t),n=i.find(a=>Date.parse(a.start)<=r&&r<Date.parse(a.end))??null,s=n?Date.parse(n.end):r,l=i.find(a=>a!==n&&Date.parse(a.start)>=s)??null;return{now:n,next:l}}function Nt(o,t){let e=o.find(r=>r.name===t);return e?[e,...o.filter(r=>r!==e)]:o}function Ot(o){if(!o)return null;if(o.startsWith("sensor.guida_tv_"))return o;let t=o.split(".",2)[1];return t?`sensor.guida_tv_${t}_programme`:null}var at=["film","fiction","entertainment","news","sport","documentary","kids","other"],ae={film:{light:"#257de0",dark:"#338ced"},fiction:{light:"#f47230",dark:"#e76624"},entertainment:{light:"#00b894",dark:"#00a888"},news:{light:"#f2a600",dark:"#d28e05"},sport:{light:"#ee7fac",dark:"#e24d8b"},documentary:{light:"#008a17",dark:"#0aac23"},kids:{light:"#6a4ce2",dark:"#9887ef"},other:{light:"#9c9c9c",dark:"#6b6b6b"}},le={en:{film:"Film",fiction:"Fiction",entertainment:"Entertainment",news:"News",sport:"Sport",documentary:"Documentary",kids:"Kids",other:"Other"},it:{film:"Film",fiction:"Fiction",entertainment:"Intrattenimento",news:"Informazione",sport:"Sport",documentary:"Documentari",kids:"Ragazzi",other:"Altro"}};function Mt(o){return at.includes(o)}function E(o,t){let e=ae[Mt(o)?o:"other"];return t?e.dark:e.light}function k(o,t){return le[t.startsWith("it")?"it":"en"][Mt(o)?o:"other"]}var ce={en:{next:"Next",followed:"On TV",nothing:"No programme",loading:"Loading the guide\u2026",not_loaded:"Guida TV is not set up, or has no guide yet.",now:"Now",today:"Today",tomorrow:"Tomorrow",morning:"Morning",afternoon:"Afternoon",evening:"Evening",night:"Night",empty:"Nothing here.",views:"Views",categories:"Categories",channels:"Channels",sections:"Sections"},it:{next:"Poi",followed:"Sulla TV",nothing:"Nessun programma",loading:"Carico la guida\u2026",not_loaded:"Guida TV non \xE8 configurata o non ha ancora una guida.",now:"Ora",today:"Oggi",tomorrow:"Domani",morning:"Mattina",afternoon:"Pomeriggio",evening:"Sera",night:"Notte",empty:"Niente qui.",views:"Viste",categories:"Categorie",channels:"Canali",sections:"Fasce"}};function g(o,t){return ce[o.startsWith("it")?"it":"en"][t]}function W(o,t,e,r){return d`<div class="chips" aria-label=${g(e,"categories")}>
    ${at.filter(i=>i!=="other").map(i=>d`
      <button class="chip ${o===i?"on":""}" aria-pressed=${o===i?"true":"false"}
        style="--category: ${E(i,t)}"
        @click=${()=>r(o===i?null:i)}>
        ${k(i,e)}
      </button>`)}
  </div>`}var T=["morning","afternoon","evening","night"],lt="Europe/Rome",Ut=new Intl.DateTimeFormat("en-GB",{timeZone:lt,hour:"numeric",hourCycle:"h23"}),de=new Intl.DateTimeFormat("it-IT",{timeZone:lt,hour:"2-digit",minute:"2-digit"});function ct(o,t,e){let r=t.getTime()-o.getTime();return r<=0?e>=o?1:0:Math.min(1,Math.max(0,(e.getTime()-o.getTime())/r))}function Ht(o){let t=Number(Ut.format(o));return t<6?"night":t<12?"morning":t<18?"afternoon":"evening"}function w(o){return de.format(o)}var he=new Intl.DateTimeFormat("en-CA",{timeZone:lt,year:"numeric",month:"2-digit",day:"2-digit"});function It(o){let t=Number(Ut.format(o));return he.format(t<6?new Date(o.getTime()-12*36e5):o)}function dt(o,t){return o.filter(e=>t===null||e.category===t).sort((e,r)=>Date.parse(e.start)-Date.parse(r.start)||e.channel_id-r.channel_id)}function Lt(o){let t=Object.fromEntries(T.map(r=>[r,[]])),e=!1;for(let r of o){let i=Ht(new Date(r.start));i!=="night"&&(e=!0),t[i==="night"&&!e?"morning":i].push(r)}return t}function zt(o,t,e,r){let i=r.getTime();return dt(o,e).find(n=>Date.parse(n.end)>i&&(e!==null||n.channel_id===t))}function Vt(o,t,e,r){return e===null?o:o.filter(i=>B(t,i.id,r).now?.category===e)}function G(o,t){let e=(t?o.logo_dark:o.logo)??o.logo??o.logo_dark;return e?d`<img class="logo" src=${e} alt=${o.name} title=${o.name} loading="lazy" />`:d`<span class="logo text" title=${o.name}>${o.name}</span>`}function pe(o,t){let{now:e,next:r}=B(t.programmes,o.id,t.now),i=E(e?.category??"other",t.dark),n=o.id===t.followed;return d`
    <div class="row ${n?"followed":""}" style="--category: ${i}"
      title=${e?k(e.category,t.language):c}>
      ${G(o,t.dark)}
      <div class="body">
        ${e?d`
              <div class="title">${e.title}</div>
              <div class="meta">
                <span>${w(new Date(e.start))}–${w(new Date(e.end))}</span>
                ${n?d`<span class="badge">${g(t.language,"followed")}</span>`:c}
              </div>
              <div class="progress" role="progressbar" aria-valuemin="0" aria-valuemax="100"
                aria-valuenow=${Math.round(ct(new Date(e.start),new Date(e.end),t.now)*100)}>
                <div style="width: ${ct(new Date(e.start),new Date(e.end),t.now)*100}%"></div>
              </div>`:d`<div class="title dim">${g(t.language,"nothing")}</div>`}
        ${r?d`<div class="next">${g(t.language,"next")} ${w(new Date(r.start))} · ${r.title}</div>`:c}
      </div>
    </div>`}function jt(o){let t=Vt(o.channels,o.programmes,o.category,o.now);return d`
    ${W(o.category,o.dark,o.language,o.pickCategory)}
    <div class="now">
      ${t.length?t.map(e=>pe(e,o)):d`<div class="empty">${g(o.language,"empty")}</div>`}
    </div>`}var Ft=v`
  .row {
    display: flex;
    gap: 10px;
    align-items: flex-start;
    padding: 6px 12px 6px 8px;
    border-left: 4px solid var(--category);
    border-radius: 4px;
  }
  .row + .row {
    border-top: 1px solid var(--divider-color);
  }
  .row.followed {
    background: color-mix(in srgb, var(--primary-color) 10%, transparent);
  }
  .logo {
    flex: none;
    width: 40px;
    height: 28px;
    object-fit: contain;
  }
  .logo.text {
    display: flex;
    align-items: center;
    font-size: 10px;
    line-height: 1.1;
    overflow: hidden;
    color: var(--secondary-text-color);
  }
  .body {
    flex: 1;
    min-width: 0;
  }
  .title {
    font-size: 14px;
    font-weight: 500;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }
  .dim {
    color: var(--secondary-text-color);
    font-weight: normal;
  }
  .meta {
    display: flex;
    flex-wrap: wrap;
    gap: 2px 8px;
    font-size: 11px;
    color: var(--secondary-text-color);
  }
  .badge {
    color: var(--primary-color);
    font-weight: 500;
  }
  .progress {
    height: 3px;
    margin: 4px 0 3px;
    border-radius: 2px;
    background: var(--divider-color);
    overflow: hidden;
  }
  .now .empty {
    padding: 12px;
    color: var(--secondary-text-color);
  }
  .progress > div {
    height: 100%;
    border-radius: 2px;
    background: var(--category);
  }
  .next {
    font-size: 11px;
    color: var(--secondary-text-color);
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }
`;function ht(o){return`${o.channel_id}@${o.start}`}function ge(o,t,e){let r=ht(o),i=t.now.getTime(),n=Date.parse(o.end)<=i,s=Date.parse(o.start)<=i&&i<Date.parse(o.end),l=t.open===r,a=e.get(o.channel_id),p=[o.genre,o.subgenre].filter(Boolean).join(" \xB7 ");return d`
    <li class="item ${n?"past":""} ${s?"on-air":""}" data-key=${r}
      title=${k(o.category,t.language)} style="--category: ${E(o.category,t.dark)}">
      <button class="line" aria-expanded=${l?"true":"false"} @click=${()=>t.toggle(r)}>
        <span class="time">${w(new Date(o.start))}</span>
        ${t.category&&a?G(a,t.dark):c}
        <span class="what">
          <span class="title">${o.title}</span>
        </span>
      </button>
      ${l?d`<div class="synopsis">
            ${p?d`<div class="details">${p} · ${w(new Date(o.start))}–${w(new Date(o.end))}</div>`:c}
            ${o.synopsis?d`<p>${o.synopsis}</p>`:c}
          </div>`:c}
    </li>`}function Bt(o){let t=new Map(o.channels.map(i=>[i.id,i])),e=o.category?o.programmes.filter(i=>t.has(i.channel_id)):o.programmes.filter(i=>i.channel_id===o.channelId),r=Lt(dt(e,o.category));return d`
    ${o.category?c:d`<div class="logos" role="tablist" aria-label=${g(o.language,"channels")}>
          ${o.channels.map(i=>d`
            <button role="tab" class="pick ${i.id===o.channelId?"picked":""}"
              aria-selected=${i.id===o.channelId?"true":"false"} @click=${()=>o.pickChannel(i.id)}>
              ${G(i,o.dark)}
            </button>`)}
        </div>`}
    ${W(o.category,o.dark,o.language,o.pickCategory)}
    <div class="chips sections" aria-label=${g(o.language,"sections")}>
      ${T.map(i=>d`
        <button class="chip plain" ?disabled=${!r[i].length} @click=${()=>o.jump(i)}>${g(o.language,i)}</button>`)}
    </div>
    <div class="list">
      ${T.every(i=>!r[i].length)?d`<div class="empty">${g(o.language,"empty")}</div>`:T.filter(i=>r[i].length).map(i=>d`
            <h3 class="section" data-section=${i}>${g(o.language,i)}</h3>
            <ul>${r[i].map(n=>ge(n,o,t))}</ul>`)}
    </div>`}var Wt=v`
  .logos, .chips {
    display: flex;
    gap: 6px;
    overflow-x: auto;
    padding: 6px 12px;
    scrollbar-width: none;
  }
  .logos::-webkit-scrollbar, .chips::-webkit-scrollbar {
    display: none;
  }
  .chips.sections {
    padding-top: 0;
  }
  button {
    font: inherit;
    color: inherit;
    background: none;
    border: none;
    padding: 0;
    cursor: pointer;
    text-align: left;
  }
  .pick {
    flex: none;
    padding: 2px 4px;
    border-radius: 8px;
    border: 2px solid transparent;
  }
  .pick.picked {
    border-color: var(--primary-color);
  }
  .chip {
    flex: none;
    font-size: 12px;
    padding: 3px 10px;
    border-radius: 14px;
    border: 1px solid var(--divider-color);
    white-space: nowrap;
  }
  .chip:not(.plain)::before {
    content: "";
    display: inline-block;
    width: 8px;
    height: 8px;
    margin-right: 6px;
    border-radius: 50%;
    background: var(--category);
  }
  .chip.on {
    border-color: var(--category);
    background: color-mix(in srgb, var(--category) 18%, transparent);
  }
  .chip:disabled {
    opacity: 0.4;
    cursor: default;
  }
  .list {
    max-height: 480px;
    overflow-y: auto;
    position: relative;
    padding: 0 12px 12px;
  }
  .section {
    margin: 0;
    padding: 6px 0 2px;
    font-size: 12px;
    font-weight: 500;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    color: var(--secondary-text-color);
  }
  ul {
    list-style: none;
    margin: 0;
    padding: 0;
  }
  .item {
    border-left: 4px solid var(--category);
    border-radius: 4px;
    margin: 3px 0;
  }
  .item.past {
    opacity: 0.45;
  }
  .item.on-air {
    background: color-mix(in srgb, var(--category) 12%, transparent);
  }
  .line {
    display: flex;
    gap: 10px;
    align-items: center;
    width: 100%;
    padding: 4px 8px;
    min-height: 36px;
    box-sizing: border-box;
  }
  .time {
    flex: none;
    width: 40px;
    font-size: 13px;
    font-variant-numeric: tabular-nums;
    color: var(--secondary-text-color);
  }
  .line .logo {
    width: 36px;
    height: 24px;
  }
  .what {
    display: flex;
    flex-direction: column;
    min-width: 0;
  }
  .what .title {
    font-size: 14px;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }
  .synopsis {
    padding: 0 8px 10px 60px;
    font-size: 13px;
    color: var(--secondary-text-color);
  }
  .synopsis p {
    margin: 4px 0 0;
  }
  .empty {
    padding: 16px 0;
    color: var(--secondary-text-color);
  }
`;var ue=6e4,Gt=60*6e4,me=10*6e4;function pt(o){return It(new Date(o.getTime()-me))}var gt=class extends ${constructor(){super(...arguments);this._programmes=[];this._days={today:[],tomorrow:[]};this._view="now";this._channelId=null;this._category=null;this._open=null;this._scrolled="";this._shownChannel=null;this._now=new Date;this._loadedAt=0;this._loadedDay="";this._loading=!1}static{this.properties={hass:{attribute:!1},_config:{state:!0},_channels:{state:!0},_programmes:{state:!0},_error:{state:!0},_now:{state:!0},_view:{state:!0},_channelId:{state:!0},_category:{state:!0},_open:{state:!0}}}static getStubConfig(){return{}}static getConfigForm(){return Rt(document.documentElement.lang||navigator.language||"en")}setConfig(e){this._config=st(e),this._view=this._config.default_view??"now",this._config.height?this.style.setProperty("--guida-tv-height",this._config.height):this.style.removeProperty("--guida-tv-height")}getCardSize(){return 1+(this._channels?.length??3)*2}getGridOptions(){return{columns:"full",min_columns:6}}connectedCallback(){super.connectedCallback(),this._now=new Date,this._timer=setInterval(()=>{this._now=new Date,(Date.now()-this._loadedAt>Gt||pt(this._now)!==this._loadedDay)&&this._load()},ue)}disconnectedCallback(){super.disconnectedCallback(),clearInterval(this._timer)}willUpdate(e){e.has("hass")&&this.hass&&!this._loadedAt&&!this._loading&&this._load()}async _load(){if(!(!this.hass||this._loading)){this._loading=!0;try{let[e,r,i]=await Promise.all([this.hass.callWS({type:"guida_tv/channels"}),this.hass.callWS({type:"guida_tv/programmes",day:"today"}),this.hass.callWS({type:"guida_tv/programmes",day:"tomorrow"})]),n=new Set;this._programmes=[...r,...i].filter(s=>{let l=`${s.channel_id}@${s.start}`;return n.has(l)?!1:(n.add(l),!0)}),this._days={today:r,tomorrow:i},this._channels=e,this._error=void 0,this._loadedAt=Date.now(),this._loadedDay=pt(new Date)}catch(e){this._error=e.code==="not_loaded"?"not_loaded":String(e.message??e),this._loadedAt=Date.now()-Gt+5*6e4,this._loadedDay=pt(new Date)}finally{this._loading=!1}}}get _language(){return this.hass?.locale?.language??this.hass?.language??"en"}_followed(e){let r=Ot(this._config?.followed_player),i=r?this.hass?.states[r]?.attributes.channel:null;return typeof i=="string"&&e.some(n=>n.name===i)?i:null}render(){if(!this.hass||!this._config)return c;let e=this._language;if(this._error)return d`<ha-card><div class="message">${this._error==="not_loaded"?g(e,"not_loaded"):this._error}</div></ha-card>`;if(!this._channels)return d`<ha-card><div class="message">${g(e,"loading")}</div></ha-card>`;let r=this._followed(this._channels),i=Nt(this._channels,r),n=!!this.hass.themes?.darkMode,s=this._view,l=this._channelId??i[0]?.id??null;return this._shownChannel=l,d`<ha-card class=${this._config.height?"fixed":""}>
      <div class="tabs" role="tablist" aria-label=${g(e,"views")}>
        ${I.map(a=>d`
          <button role="tab" class="tab ${a===s?"on":""}" aria-selected=${a===s?"true":"false"}
            @click=${()=>this._pickView(a)}>${g(e,a)}</button>`)}
      </div>
      ${s==="now"?jt({channels:i,programmes:this._programmes,followed:r?i[0].id:null,now:this._now,dark:n,language:e,category:this._category,pickCategory:a=>{this._category=a}}):Bt({channels:i,programmes:this._days[s],channelId:l,category:this._category,open:this._open,now:this._now,dark:n,language:e,pickChannel:a=>{this._channelId=a,this._category=null,this._open=null},pickCategory:a=>{this._category=a,this._open=null},toggle:a=>{this._open=this._open===a?null:a},jump:a=>this._scrollTo(`[data-section="${a}"]`)})}
    </ha-card>`}_pickView(e){this._view=e,this._open=null}_scrollTo(e){let r=this.renderRoot.querySelector(".list"),i=r?.querySelector(e);!r||!i||(r.scrollTop=i.getBoundingClientRect().top-r.getBoundingClientRect().top+r.scrollTop)}updated(){if(this._view==="now"||!this._channels)return;let e=`${this._view}|${this._shownChannel}|${this._category}|${this._loadedAt}`;if(e===this._scrolled)return;this._scrolled=e;let r=this._view==="today"?zt(this._days.today,this._shownChannel,this._category,this._now):void 0;r?this._scrollTo(`[data-key="${ht(r)}"]`):this.renderRoot.querySelector(".list")?.scrollTo({top:0})}static{this.styles=[v`
      ha-card {
        overflow: hidden;
      }
      /* With a height, the tabs and chips stay put and the list scrolls. */
      ha-card.fixed {
        height: var(--guida-tv-height);
        display: flex;
        flex-direction: column;
      }
      ha-card.fixed > * {
        flex: none;
      }
      ha-card.fixed > .now,
      ha-card.fixed > .list {
        flex: 1 1 auto;
        min-height: 0;
        max-height: none;
        overflow-y: auto;
      }
      .tabs {
        display: flex;
        border-bottom: 1px solid var(--divider-color);
      }
      .tab {
        flex: 1;
        font: inherit;
        color: var(--secondary-text-color);
        background: none;
        border: none;
        border-bottom: 2px solid transparent;
        padding: 10px 8px 8px;
        text-align: center;
        cursor: pointer;
      }
      .tab.on {
        color: var(--primary-text-color);
        border-bottom-color: var(--primary-color);
        font-weight: 500;
      }
      .message {
        padding: 16px;
        color: var(--secondary-text-color);
      }
    `,Ft,Wt]}};customElements.get("guida-tv-card")||customElements.define("guida-tv-card",gt);window.customCards=window.customCards??[];window.customCards.some(o=>o.type==="guida-tv-card")||window.customCards.push({type:"guida-tv-card",name:"Guida TV",description:"What is on now, today and tomorrow on the picked channels.",preview:!1});export{gt as GuidaTvCard};
