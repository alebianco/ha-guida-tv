var V=globalThis,F=V.ShadowRoot&&(V.ShadyCSS===void 0||V.ShadyCSS.nativeShadow)&&"adoptedStyleSheets"in Document.prototype&&"replace"in CSSStyleSheet.prototype,Z=Symbol(),mt=new WeakMap,R=class{constructor(t,e,r){if(this._$cssResult$=!0,r!==Z)throw Error("CSSResult is not constructable. Use `unsafeCSS` or `css` instead.");this.cssText=t,this.t=e}get styleSheet(){let t=this.o,e=this.t;if(F&&t===void 0){let r=e!==void 0&&e.length===1;r&&(t=mt.get(e)),t===void 0&&((this.o=t=new CSSStyleSheet).replaceSync(this.cssText),r&&mt.set(e,t))}return t}toString(){return this.cssText}},ft=o=>new R(typeof o=="string"?o:o+"",void 0,Z),v=(o,...t)=>{let e=o.length===1?o[0]:t.reduce((r,n,i)=>r+(s=>{if(s._$cssResult$===!0)return s.cssText;if(typeof s=="number")return s;throw Error("Value passed to 'css' function must be a 'css' function result: "+s+". Use 'unsafeCSS' to pass non-literal values, but take care to ensure page security.")})(n)+o[i+1],o[0]);return new R(e,o,Z)},yt=(o,t)=>{if(F)o.adoptedStyleSheets=t.map(e=>e instanceof CSSStyleSheet?e:e.styleSheet);else for(let e of t){let r=document.createElement("style"),n=V.litNonce;n!==void 0&&r.setAttribute("nonce",n),r.textContent=e.cssText,o.appendChild(r)}},J=F?o=>o:o=>o instanceof CSSStyleSheet?(t=>{let e="";for(let r of t.cssRules)e+=r.cssText;return ft(e)})(o):o;var{is:Jt,defineProperty:Yt,getOwnPropertyDescriptor:Xt,getOwnPropertyNames:Qt,getOwnPropertySymbols:te,getPrototypeOf:ee}=Object,j=globalThis,_t=j.trustedTypes,oe=_t?_t.emptyScript:"",re=j.reactiveElementPolyfillSupport,O=(o,t)=>o,Y={toAttribute(o,t){switch(t){case Boolean:o=o?oe:null;break;case Object:case Array:o=o==null?o:JSON.stringify(o)}return o},fromAttribute(o,t){let e=o;switch(t){case Boolean:e=o!==null;break;case Number:e=o===null?null:Number(o);break;case Object:case Array:try{e=JSON.parse(o)}catch{e=null}}return e}},$t=(o,t)=>!Jt(o,t),wt={attribute:!0,type:String,converter:Y,reflect:!1,useDefault:!1,hasChanged:$t};Symbol.metadata??=Symbol("metadata"),j.litPropertyMetadata??=new WeakMap;var f=class extends HTMLElement{static addInitializer(t){this._$Ei(),(this.l??=[]).push(t)}static get observedAttributes(){return this.finalize(),this._$Eh&&[...this._$Eh.keys()]}static createProperty(t,e=wt){if(e.state&&(e.attribute=!1),this._$Ei(),this.prototype.hasOwnProperty(t)&&((e=Object.create(e)).wrapped=!0),this.elementProperties.set(t,e),!e.noAccessor){let r=Symbol(),n=this.getPropertyDescriptor(t,r,e);n!==void 0&&Yt(this.prototype,t,n)}}static getPropertyDescriptor(t,e,r){let{get:n,set:i}=Xt(this.prototype,t)??{get(){return this[e]},set(s){this[e]=s}};return{get:n,set(s){let c=n?.call(this);i?.call(this,s),this.requestUpdate(t,c,r)},configurable:!0,enumerable:!0}}static getPropertyOptions(t){return this.elementProperties.get(t)??wt}static _$Ei(){if(this.hasOwnProperty(O("elementProperties")))return;let t=ee(this);t.finalize(),t.l!==void 0&&(this.l=[...t.l]),this.elementProperties=new Map(t.elementProperties)}static finalize(){if(this.hasOwnProperty(O("finalized")))return;if(this.finalized=!0,this._$Ei(),this.hasOwnProperty(O("properties"))){let e=this.properties,r=[...Qt(e),...te(e)];for(let n of r)this.createProperty(n,e[n])}let t=this[Symbol.metadata];if(t!==null){let e=litPropertyMetadata.get(t);if(e!==void 0)for(let[r,n]of e)this.elementProperties.set(r,n)}this._$Eh=new Map;for(let[e,r]of this.elementProperties){let n=this._$Eu(e,r);n!==void 0&&this._$Eh.set(n,e)}this.elementStyles=this.finalizeStyles(this.styles)}static finalizeStyles(t){let e=[];if(Array.isArray(t)){let r=new Set(t.flat(1/0).reverse());for(let n of r)e.unshift(J(n))}else t!==void 0&&e.push(J(t));return e}static _$Eu(t,e){let r=e.attribute;return r===!1?void 0:typeof r=="string"?r:typeof t=="string"?t.toLowerCase():void 0}constructor(){super(),this._$Ep=void 0,this.isUpdatePending=!1,this.hasUpdated=!1,this._$Em=null,this._$Ev()}_$Ev(){this._$ES=new Promise(t=>this.enableUpdating=t),this._$AL=new Map,this._$E_(),this.requestUpdate(),this.constructor.l?.forEach(t=>t(this))}addController(t){(this._$EO??=new Set).add(t),this.renderRoot!==void 0&&this.isConnected&&t.hostConnected?.()}removeController(t){this._$EO?.delete(t)}_$E_(){let t=new Map,e=this.constructor.elementProperties;for(let r of e.keys())this.hasOwnProperty(r)&&(t.set(r,this[r]),delete this[r]);t.size>0&&(this._$Ep=t)}createRenderRoot(){let t=this.shadowRoot??this.attachShadow(this.constructor.shadowRootOptions);return yt(t,this.constructor.elementStyles),t}connectedCallback(){this.renderRoot??=this.createRenderRoot(),this.enableUpdating(!0),this._$EO?.forEach(t=>t.hostConnected?.())}enableUpdating(t){}disconnectedCallback(){this._$EO?.forEach(t=>t.hostDisconnected?.())}attributeChangedCallback(t,e,r){this._$AK(t,r)}_$ET(t,e){let r=this.constructor.elementProperties.get(t),n=this.constructor._$Eu(t,r);if(n!==void 0&&r.reflect===!0){let i=(r.converter?.toAttribute!==void 0?r.converter:Y).toAttribute(e,r.type);this._$Em=t,i==null?this.removeAttribute(n):this.setAttribute(n,i),this._$Em=null}}_$AK(t,e){let r=this.constructor,n=r._$Eh.get(t);if(n!==void 0&&this._$Em!==n){let i=r.getPropertyOptions(n),s=typeof i.converter=="function"?{fromAttribute:i.converter}:i.converter?.fromAttribute!==void 0?i.converter:Y;this._$Em=n;let c=s.fromAttribute(e,i.type);this[n]=c??this._$Ej?.get(n)??c,this._$Em=null}}requestUpdate(t,e,r,n=!1,i){if(t!==void 0){let s=this.constructor;if(n===!1&&(i=this[t]),r??=s.getPropertyOptions(t),!((r.hasChanged??$t)(i,e)||r.useDefault&&r.reflect&&i===this._$Ej?.get(t)&&!this.hasAttribute(s._$Eu(t,r))))return;this.C(t,e,r)}this.isUpdatePending===!1&&(this._$ES=this._$EP())}C(t,e,{useDefault:r,reflect:n,wrapped:i},s){r&&!(this._$Ej??=new Map).has(t)&&(this._$Ej.set(t,s??e??this[t]),i!==!0||s!==void 0)||(this._$AL.has(t)||(this.hasUpdated||r||(e=void 0),this._$AL.set(t,e)),n===!0&&this._$Em!==t&&(this._$Eq??=new Set).add(t))}async _$EP(){this.isUpdatePending=!0;try{await this._$ES}catch(e){Promise.reject(e)}let t=this.scheduleUpdate();return t!=null&&await t,!this.isUpdatePending}scheduleUpdate(){return this.performUpdate()}performUpdate(){if(!this.isUpdatePending)return;if(!this.hasUpdated){if(this.renderRoot??=this.createRenderRoot(),this._$Ep){for(let[n,i]of this._$Ep)this[n]=i;this._$Ep=void 0}let r=this.constructor.elementProperties;if(r.size>0)for(let[n,i]of r){let{wrapped:s}=i,c=this[n];s!==!0||this._$AL.has(n)||c===void 0||this.C(n,void 0,i,c)}}let t=!1,e=this._$AL;try{t=this.shouldUpdate(e),t?(this.willUpdate(e),this._$EO?.forEach(r=>r.hostUpdate?.()),this.update(e)):this._$EM()}catch(r){throw t=!1,this._$EM(),r}t&&this._$AE(e)}willUpdate(t){}_$AE(t){this._$EO?.forEach(e=>e.hostUpdated?.()),this.hasUpdated||(this.hasUpdated=!0,this.firstUpdated(t)),this.updated(t)}_$EM(){this._$AL=new Map,this.isUpdatePending=!1}get updateComplete(){return this.getUpdateComplete()}getUpdateComplete(){return this._$ES}shouldUpdate(t){return!0}update(t){this._$Eq&&=this._$Eq.forEach(e=>this._$ET(e,this[e])),this._$EM()}updated(t){}firstUpdated(t){}};f.elementStyles=[],f.shadowRootOptions={mode:"open"},f[O("elementProperties")]=new Map,f[O("finalized")]=new Map,re?.({ReactiveElement:f}),(j.reactiveElementVersions??=[]).push("2.1.2");var nt=globalThis,vt=o=>o,W=nt.trustedTypes,bt=W?W.createPolicy("lit-html",{createHTML:o=>o}):void 0,Et="$lit$",w=`lit$${Math.random().toFixed(9).slice(2)}$`,kt="?"+w,ne=`<${kt}>`,C=document,M=()=>C.createComment(""),U=o=>o===null||typeof o!="object"&&typeof o!="function",it=Array.isArray,ie=o=>it(o)||typeof o?.[Symbol.iterator]=="function",X=`[ 	
\f\r]`,N=/<(?:(!--|\/[^a-zA-Z])|(\/?[a-zA-Z][^>\s]*)|(\/?$))/g,xt=/-->/g,Ct=/>/g,b=RegExp(`>|${X}(?:([^\\s"'>=/]+)(${X}*=${X}*(?:[^ 	
\f\r"'\`<>=]|("|')|))|$)`,"g"),At=/'/g,St=/"/g,Pt=/^(?:script|style|textarea|title)$/i,st=o=>(t,...e)=>({_$litType$:o,strings:t,values:e}),h=st(1),Ae=st(2),Se=st(3),A=Symbol.for("lit-noChange"),l=Symbol.for("lit-nothing"),Dt=new WeakMap,x=C.createTreeWalker(C,129);function Tt(o,t){if(!it(o)||!o.hasOwnProperty("raw"))throw Error("invalid template strings array");return bt!==void 0?bt.createHTML(t):t}var se=(o,t)=>{let e=o.length-1,r=[],n,i=t===2?"<svg>":t===3?"<math>":"",s=N;for(let c=0;c<e;c++){let a=o[c],d,u,p=-1,m=0;for(;m<a.length&&(s.lastIndex=m,u=s.exec(a),u!==null);)m=s.lastIndex,s===N?u[1]==="!--"?s=xt:u[1]!==void 0?s=Ct:u[2]!==void 0?(Pt.test(u[2])&&(n=RegExp("</"+u[2],"g")),s=b):u[3]!==void 0&&(s=b):s===b?u[0]===">"?(s=n??N,p=-1):u[1]===void 0?p=-2:(p=s.lastIndex-u[2].length,d=u[1],s=u[3]===void 0?b:u[3]==='"'?St:At):s===St||s===At?s=b:s===xt||s===Ct?s=N:(s=b,n=void 0);let _=s===b&&o[c+1].startsWith("/>")?" ":"";i+=s===N?a+ne:p>=0?(r.push(d),a.slice(0,p)+Et+a.slice(p)+w+_):a+w+(p===-2?c:_)}return[Tt(o,i+(o[e]||"<?>")+(t===2?"</svg>":t===3?"</math>":"")),r]},H=class o{constructor({strings:t,_$litType$:e},r){let n;this.parts=[];let i=0,s=0,c=t.length-1,a=this.parts,[d,u]=se(t,e);if(this.el=o.createElement(d,r),x.currentNode=this.el.content,e===2||e===3){let p=this.el.content.firstChild;p.replaceWith(...p.childNodes)}for(;(n=x.nextNode())!==null&&a.length<c;){if(n.nodeType===1){if(n.hasAttributes())for(let p of n.getAttributeNames())if(p.endsWith(Et)){let m=u[s++],_=n.getAttribute(p).split(w),z=/([.?@])?(.*)/.exec(m);a.push({type:1,index:i,name:z[2],strings:_,ctor:z[1]==="."?tt:z[1]==="?"?et:z[1]==="@"?ot:D}),n.removeAttribute(p)}else p.startsWith(w)&&(a.push({type:6,index:i}),n.removeAttribute(p));if(Pt.test(n.tagName)){let p=n.textContent.split(w),m=p.length-1;if(m>0){n.textContent=W?W.emptyScript:"";for(let _=0;_<m;_++)n.append(p[_],M()),x.nextNode(),a.push({type:2,index:++i});n.append(p[m],M())}}}else if(n.nodeType===8)if(n.data===kt)a.push({type:2,index:i});else{let p=-1;for(;(p=n.data.indexOf(w,p+1))!==-1;)a.push({type:7,index:i}),p+=w.length-1}i++}}static createElement(t,e){let r=C.createElement("template");return r.innerHTML=t,r}};function S(o,t,e=o,r){if(t===A)return t;let n=r!==void 0?e._$Co?.[r]:e._$Cl,i=U(t)?void 0:t._$litDirective$;return n?.constructor!==i&&(n?._$AO?.(!1),i===void 0?n=void 0:(n=new i(o),n._$AT(o,e,r)),r!==void 0?(e._$Co??=[])[r]=n:e._$Cl=n),n!==void 0&&(t=S(o,n._$AS(o,t.values),n,r)),t}var Q=class{constructor(t,e){this._$AV=[],this._$AN=void 0,this._$AD=t,this._$AM=e}get parentNode(){return this._$AM.parentNode}get _$AU(){return this._$AM._$AU}u(t){let{el:{content:e},parts:r}=this._$AD,n=(t?.creationScope??C).importNode(e,!0);x.currentNode=n;let i=x.nextNode(),s=0,c=0,a=r[0];for(;a!==void 0;){if(s===a.index){let d;a.type===2?d=new I(i,i.nextSibling,this,t):a.type===1?d=new a.ctor(i,a.name,a.strings,this,t):a.type===6&&(d=new rt(i,this,t)),this._$AV.push(d),a=r[++c]}s!==a?.index&&(i=x.nextNode(),s++)}return x.currentNode=C,n}p(t){let e=0;for(let r of this._$AV)r!==void 0&&(r.strings!==void 0?(r._$AI(t,r,e),e+=r.strings.length-2):r._$AI(t[e])),e++}},I=class o{get _$AU(){return this._$AM?._$AU??this._$Cv}constructor(t,e,r,n){this.type=2,this._$AH=l,this._$AN=void 0,this._$AA=t,this._$AB=e,this._$AM=r,this.options=n,this._$Cv=n?.isConnected??!0}get parentNode(){let t=this._$AA.parentNode,e=this._$AM;return e!==void 0&&t?.nodeType===11&&(t=e.parentNode),t}get startNode(){return this._$AA}get endNode(){return this._$AB}_$AI(t,e=this){t=S(this,t,e),U(t)?t===l||t==null||t===""?(this._$AH!==l&&this._$AR(),this._$AH=l):t!==this._$AH&&t!==A&&this._(t):t._$litType$!==void 0?this.$(t):t.nodeType!==void 0?this.T(t):ie(t)?this.k(t):this._(t)}O(t){return this._$AA.parentNode.insertBefore(t,this._$AB)}T(t){this._$AH!==t&&(this._$AR(),this._$AH=this.O(t))}_(t){this._$AH!==l&&U(this._$AH)?this._$AA.nextSibling.data=t:this.T(C.createTextNode(t)),this._$AH=t}$(t){let{values:e,_$litType$:r}=t,n=typeof r=="number"?this._$AC(t):(r.el===void 0&&(r.el=H.createElement(Tt(r.h,r.h[0]),this.options)),r);if(this._$AH?._$AD===n)this._$AH.p(e);else{let i=new Q(n,this),s=i.u(this.options);i.p(e),this.T(s),this._$AH=i}}_$AC(t){let e=Dt.get(t.strings);return e===void 0&&Dt.set(t.strings,e=new H(t)),e}k(t){it(this._$AH)||(this._$AH=[],this._$AR());let e=this._$AH,r,n=0;for(let i of t)n===e.length?e.push(r=new o(this.O(M()),this.O(M()),this,this.options)):r=e[n],r._$AI(i),n++;n<e.length&&(this._$AR(r&&r._$AB.nextSibling,n),e.length=n)}_$AR(t=this._$AA.nextSibling,e){for(this._$AP?.(!1,!0,e);t!==this._$AB;){let r=vt(t).nextSibling;vt(t).remove(),t=r}}setConnected(t){this._$AM===void 0&&(this._$Cv=t,this._$AP?.(t))}},D=class{get tagName(){return this.element.tagName}get _$AU(){return this._$AM._$AU}constructor(t,e,r,n,i){this.type=1,this._$AH=l,this._$AN=void 0,this.element=t,this.name=e,this._$AM=n,this.options=i,r.length>2||r[0]!==""||r[1]!==""?(this._$AH=Array(r.length-1).fill(new String),this.strings=r):this._$AH=l}_$AI(t,e=this,r,n){let i=this.strings,s=!1;if(i===void 0)t=S(this,t,e,0),s=!U(t)||t!==this._$AH&&t!==A,s&&(this._$AH=t);else{let c=t,a,d;for(t=i[0],a=0;a<i.length-1;a++)d=S(this,c[r+a],e,a),d===A&&(d=this._$AH[a]),s||=!U(d)||d!==this._$AH[a],d===l?t=l:t!==l&&(t+=(d??"")+i[a+1]),this._$AH[a]=d}s&&!n&&this.j(t)}j(t){t===l?this.element.removeAttribute(this.name):this.element.setAttribute(this.name,t??"")}},tt=class extends D{constructor(){super(...arguments),this.type=3}j(t){this.element[this.name]=t===l?void 0:t}},et=class extends D{constructor(){super(...arguments),this.type=4}j(t){this.element.toggleAttribute(this.name,!!t&&t!==l)}},ot=class extends D{constructor(t,e,r,n,i){super(t,e,r,n,i),this.type=5}_$AI(t,e=this){if((t=S(this,t,e,0)??l)===A)return;let r=this._$AH,n=t===l&&r!==l||t.capture!==r.capture||t.once!==r.once||t.passive!==r.passive,i=t!==l&&(r===l||n);n&&this.element.removeEventListener(this.name,this,r),i&&this.element.addEventListener(this.name,this,t),this._$AH=t}handleEvent(t){typeof this._$AH=="function"?this._$AH.call(this.options?.host??this.element,t):this._$AH.handleEvent(t)}},rt=class{constructor(t,e,r){this.element=t,this.type=6,this._$AN=void 0,this._$AM=e,this.options=r}get _$AU(){return this._$AM._$AU}_$AI(t){S(this,t)}};var ae=nt.litHtmlPolyfillSupport;ae?.(H,I),(nt.litHtmlVersions??=[]).push("3.3.3");var Rt=(o,t,e)=>{let r=e?.renderBefore??t,n=r._$litPart$;if(n===void 0){let i=e?.renderBefore??null;r._$litPart$=n=new I(t.insertBefore(M(),i),i,void 0,e??{})}return n._$AI(o),n};var at=globalThis,$=class extends f{constructor(){super(...arguments),this.renderOptions={host:this},this._$Do=void 0}createRenderRoot(){let t=super.createRenderRoot();return this.renderOptions.renderBefore??=t.firstChild,t}update(t){let e=this.render();this.hasUpdated||(this.renderOptions.isConnected=this.isConnected),super.update(t),this._$Do=Rt(e,this.renderRoot,this.renderOptions)}connectedCallback(){super.connectedCallback(),this._$Do?.setConnected(!0)}disconnectedCallback(){super.disconnectedCallback(),this._$Do?.setConnected(!1)}render(){return A}};$._$litElement$=!0,$.finalized=!0,at.litElementHydrateSupport?.({LitElement:$});var le=at.litElementPolyfillSupport;le?.({LitElement:$});(at.litElementVersions??=[]).push("4.2.2");var L=["now","today","tomorrow"];function lt(o){if(o.default_view&&!L.includes(o.default_view))throw new Error(`default_view must be one of ${L.join(", ")}`);let t=o.height;if(t===void 0)return o;let e;if(typeof t=="number"&&t>0)e=`${t}px`;else if(typeof t=="string"&&t.trim()&&!/[;{}]/.test(t))e=t.trim();else throw new Error("height must be a CSS length, like 600px or calc(100vh - 160px)");return{...o,height:e}}var ce={en:{followed_player:["Followed player","Its channel comes first in Now and opens Today."],default_view:["Default view","The tab the card opens on."],height:["Height","A CSS length, like 600px or calc(100vh - 150px): the tabs stay put and the lists scroll. Empty: the card grows with its rows."],views:{now:"Now",today:"Today",tomorrow:"Tomorrow"}},it:{followed_player:["Lettore seguito","Il suo canale viene primo in Ora e apre Oggi."],default_view:["Vista iniziale","La scheda con cui si apre la card."],height:["Altezza","Una misura CSS, come 600px o calc(100vh - 150px): le schede restano ferme e gli elenchi scorrono. Vuota: la card cresce con le righe."],views:{now:"Ora",today:"Oggi",tomorrow:"Domani"}}};function Ot(o){let t=ce[o.startsWith("it")?"it":"en"];return{schema:[{name:"followed_player",selector:{entity:{filter:[{domain:"media_player"},{domain:"sensor",integration:"guida_tv"}]}}},{name:"default_view",selector:{select:{mode:"dropdown",options:L.map(r=>({value:r,label:t.views[r]}))}}},{name:"height",selector:{text:{}}}],computeLabel:r=>t[r.name][0],computeHelper:r=>t[r.name][1],assertConfig:r=>{lt(r)}}}function B(o,t,e){let r=e.getTime(),n=o.filter(a=>a.channel_id===t),i=n.find(a=>Date.parse(a.start)<=r&&r<Date.parse(a.end))??null,s=i?Date.parse(i.end):r,c=n.find(a=>a!==i&&Date.parse(a.start)>=s)??null;return{now:i,next:c}}function Nt(o,t){let e=o.find(r=>r.name===t);return e?[e,...o.filter(r=>r!==e)]:o}function Mt(o){if(!o)return null;if(o.startsWith("sensor.guida_tv_"))return o;let t=o.split(".",2)[1];return t?`sensor.guida_tv_${t}_programme`:null}var he=new Set(["off","standby","unavailable","unknown"]);function Ut(o,t){if(!o)return null;let e=o.startsWith("sensor.")?t[o]?.attributes.player:o;if(typeof e!="string")return null;let r=t[e]?.state;return r&&!he.has(r)?e:null}var ct=["film","fiction","entertainment","news","sport","documentary","kids","other"],de={film:{light:"#257de0",dark:"#338ced"},fiction:{light:"#f47230",dark:"#e76624"},entertainment:{light:"#00b894",dark:"#00a888"},news:{light:"#f2a600",dark:"#d28e05"},sport:{light:"#ee7fac",dark:"#e24d8b"},documentary:{light:"#008a17",dark:"#0aac23"},kids:{light:"#6a4ce2",dark:"#9887ef"},other:{light:"#9c9c9c",dark:"#6b6b6b"}},pe={en:{film:"Film",fiction:"Fiction",entertainment:"Entertainment",news:"News",sport:"Sport",documentary:"Documentary",kids:"Kids",other:"Other"},it:{film:"Film",fiction:"Fiction",entertainment:"Intrattenimento",news:"Informazione",sport:"Sport",documentary:"Documentari",kids:"Ragazzi",other:"Altro"}};function Ht(o){return ct.includes(o)}function E(o,t){let e=de[Ht(o)?o:"other"];return t?e.dark:e.light}function k(o,t){return pe[t.startsWith("it")?"it":"en"][Ht(o)?o:"other"]}var ge={en:{next:"Next",followed:"On TV",nothing:"No programme",loading:"Loading the guide\u2026",not_loaded:"Guida TV is not set up, or has no guide yet.",now:"Now",today:"Today",tomorrow:"Tomorrow",morning:"Morning",afternoon:"Afternoon",evening:"Evening",night:"Night",empty:"Nothing here.",views:"Views",categories:"Categories",channels:"Channels",sections:"Sections",watch:"Watch",watch_on:"Watch on the TV"},it:{next:"Poi",followed:"Sulla TV",nothing:"Nessun programma",loading:"Carico la guida\u2026",not_loaded:"Guida TV non \xE8 configurata o non ha ancora una guida.",now:"Ora",today:"Oggi",tomorrow:"Domani",morning:"Mattina",afternoon:"Pomeriggio",evening:"Sera",night:"Notte",empty:"Niente qui.",views:"Viste",categories:"Categorie",channels:"Canali",sections:"Fasce",watch:"Guarda",watch_on:"Guarda sulla TV"}};function g(o,t){return ge[o.startsWith("it")?"it":"en"][t]}function G(o,t,e,r){return h`<div class="chips" aria-label=${g(e,"categories")}>
    ${ct.filter(n=>n!=="other").map(n=>h`
      <button class="chip ${o===n?"on":""}" aria-pressed=${o===n?"true":"false"}
        style="--category: ${E(n,t)}"
        @click=${()=>r(o===n?null:n)}>
        ${k(n,e)}
      </button>`)}
  </div>`}var P=["morning","afternoon","evening","night"],ht="Europe/Rome",It=new Intl.DateTimeFormat("en-GB",{timeZone:ht,hour:"numeric",hourCycle:"h23"}),ue=new Intl.DateTimeFormat("it-IT",{timeZone:ht,hour:"2-digit",minute:"2-digit"});function dt(o,t,e){let r=t.getTime()-o.getTime();return r<=0?e>=o?1:0:Math.min(1,Math.max(0,(e.getTime()-o.getTime())/r))}function Lt(o){let t=Number(It.format(o));return t<6?"night":t<12?"morning":t<18?"afternoon":"evening"}function y(o){return ue.format(o)}var me=new Intl.DateTimeFormat("en-CA",{timeZone:ht,year:"numeric",month:"2-digit",day:"2-digit"});function zt(o){let t=Number(It.format(o));return me.format(t<6?new Date(o.getTime()-12*36e5):o)}function T(o){return`${o.channel_id}@${o.start}`}function fe(o,t=!0){let e=t?`${y(new Date(o.start))}\u2013${y(new Date(o.end))}`:null;return[o.genre,o.subgenre,e].filter(Boolean).join(" \xB7 ")}function Vt(o){return!!(o.genre||o.subgenre||o.synopsis)}function K(o,t=!0){let e=fe(o,t);return h`<div class="synopsis">
    ${e?h`<div class="details">${e}</div>`:l}
    ${o.synopsis?h`<p>${o.synopsis}</p>`:l}
  </div>`}function pt(o,t){return o.filter(e=>t===null||e.category===t).sort((e,r)=>Date.parse(e.start)-Date.parse(r.start)||e.channel_id-r.channel_id)}function Ft(o){let t=Object.fromEntries(P.map(r=>[r,[]])),e=!1;for(let r of o){let n=Lt(new Date(r.start));n!=="night"&&(e=!0),t[n==="night"&&!e?"morning":n].push(r)}return t}function jt(o,t,e,r){let n=r.getTime();return pt(o,e).find(i=>Date.parse(i.end)>n&&(e!==null||i.channel_id===t))}function Wt(o,t,e,r){return e===null?o:o.filter(n=>B(t,n.id,r).now?.category===e)}function q(o,t){let e=(t?o.logo_dark:o.logo)??o.logo??o.logo_dark;return e?h`<img class="logo" src=${e} alt=${o.name} title=${o.name} loading="lazy" />`:h`<span class="logo text" title=${o.name}>${o.name}</span>`}function ye(o,t){let{now:e,next:r}=B(t.programmes,o.id,t.now),n=E(e?.category??"other",t.dark),i=o.id===t.followed,s=e&&Vt(e)?T(e):null,c=s!==null&&t.open===s,a=d=>{if(!(s===null||d.target?.closest?.(".watch"))){if(d instanceof KeyboardEvent){if(d.key!=="Enter"&&d.key!==" ")return;d.preventDefault()}t.toggle(s)}};return h`
    <div class="row ${i?"followed":""} ${s?"openable":""}" style="--category: ${n}"
      title=${e?k(e.category,t.language):l}
      role=${s?"button":l} tabindex=${s?"0":l}
      aria-expanded=${s?c?"true":"false":l}
      @click=${a} @keydown=${a}>
      ${q(o,t.dark)}
      <div class="body">
        ${e?h`
              <div class="title">${e.title}</div>
              <div class="meta">
                <span>${y(new Date(e.start))}–${y(new Date(e.end))}</span>
                ${i?h`<span class="badge">${g(t.language,"followed")}</span>`:l}
                ${t.watch&&!i?h`<button class="watch" title=${g(t.language,"watch_on")}
                      @click=${()=>t.watch?.(o.id)}>▶ ${g(t.language,"watch")}</button>`:l}
              </div>
              <div class="progress" role="progressbar" aria-valuemin="0" aria-valuemax="100"
                aria-valuenow=${Math.round(dt(new Date(e.start),new Date(e.end),t.now)*100)}>
                <div style="width: ${dt(new Date(e.start),new Date(e.end),t.now)*100}%"></div>
              </div>`:h`<div class="title dim">${g(t.language,"nothing")}</div>`}
        ${r?h`<div class="next">${g(t.language,"next")} ${y(new Date(r.start))} · ${r.title}</div>`:l}
        ${c&&e?K(e,!1):l}
      </div>
    </div>`}function Bt(o){let t=Wt(o.channels,o.programmes,o.category,o.now);return h`
    ${G(o.category,o.dark,o.language,o.pickCategory)}
    <div class="now">
      ${t.length?t.map(e=>ye(e,o)):h`<div class="empty">${g(o.language,"empty")}</div>`}
    </div>`}var Gt=v`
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
  .row.openable {
    cursor: pointer;
  }
  .row.openable:focus-visible {
    outline: 2px solid var(--primary-color);
    outline-offset: -2px;
  }
  .row .synopsis {
    padding: 0;
    margin-top: 4px;
    font-size: 13px;
    color: var(--secondary-text-color);
  }
  .row .synopsis p {
    margin: 4px 0 2px;
    white-space: normal;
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
  .watch {
    margin-left: auto;
    padding: 1px 9px;
    border: none;
    border-radius: 10px;
    font: inherit;
    font-weight: 500;
    color: var(--primary-color);
    background: color-mix(in srgb, var(--primary-color) 14%, transparent);
    cursor: pointer;
  }
  .watch:hover {
    background: color-mix(in srgb, var(--primary-color) 24%, transparent);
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
`;function _e(o,t,e){let r=T(o),n=t.now.getTime(),i=Date.parse(o.end)<=n,s=Date.parse(o.start)<=n&&n<Date.parse(o.end),c=t.open===r,a=e.get(o.channel_id);return h`
    <li class="item ${i?"past":""} ${s?"on-air":""}" data-key=${r}
      title=${k(o.category,t.language)} style="--category: ${E(o.category,t.dark)}">
      <button class="line" aria-expanded=${c?"true":"false"} @click=${()=>t.toggle(r)}>
        <span class="time">${y(new Date(o.start))}</span>
        ${t.category&&a?q(a,t.dark):l}
        <span class="what">
          <span class="title">${o.title}</span>
        </span>
      </button>
      ${c?K(o):l}
    </li>`}function Kt(o){let t=new Map(o.channels.map(n=>[n.id,n])),e=o.category?o.programmes.filter(n=>t.has(n.channel_id)):o.programmes.filter(n=>n.channel_id===o.channelId),r=Ft(pt(e,o.category));return h`
    ${o.category?l:h`<div class="logos" role="tablist" aria-label=${g(o.language,"channels")}>
          ${o.channels.map(n=>h`
            <button role="tab" class="pick ${n.id===o.channelId?"picked":""}"
              aria-selected=${n.id===o.channelId?"true":"false"} @click=${()=>o.pickChannel(n.id)}>
              ${q(n,o.dark)}
            </button>`)}
        </div>`}
    ${G(o.category,o.dark,o.language,o.pickCategory)}
    <div class="chips sections" aria-label=${g(o.language,"sections")}>
      ${P.map(n=>h`
        <button class="chip plain" ?disabled=${!r[n].length} @click=${()=>o.jump(n)}>${g(o.language,n)}</button>`)}
    </div>
    <div class="list">
      ${P.every(n=>!r[n].length)?h`<div class="empty">${g(o.language,"empty")}</div>`:P.filter(n=>r[n].length).map(n=>h`
            <h3 class="section" data-section=${n}>${g(o.language,n)}</h3>
            <ul>${r[n].map(i=>_e(i,o,t))}</ul>`)}
    </div>`}var qt=v`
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
`;var we=6e4,Zt=60*6e4,$e=10*6e4;function gt(o){return zt(new Date(o.getTime()-$e))}var ut=class extends ${constructor(){super(...arguments);this._programmes=[];this._days={today:[],tomorrow:[]};this._view="now";this._channelId=null;this._category=null;this._open=null;this._scrolled="";this._shownChannel=null;this._now=new Date;this._loadedAt=0;this._loadedDay="";this._loading=!1}static{this.properties={hass:{attribute:!1},_config:{state:!0},_channels:{state:!0},_programmes:{state:!0},_error:{state:!0},_now:{state:!0},_view:{state:!0},_channelId:{state:!0},_category:{state:!0},_open:{state:!0}}}static getStubConfig(){return{}}static getConfigForm(){return Ot(document.documentElement.lang||navigator.language||"en")}setConfig(e){this._config=lt(e),this._view=this._config.default_view??"now",this._config.height?this.style.setProperty("--guida-tv-height",this._config.height):this.style.removeProperty("--guida-tv-height")}getCardSize(){return 1+(this._channels?.length??3)*2}getGridOptions(){return{columns:"full",min_columns:6}}connectedCallback(){super.connectedCallback(),this._now=new Date,this._timer=setInterval(()=>{this._now=new Date,(Date.now()-this._loadedAt>Zt||gt(this._now)!==this._loadedDay)&&this._load()},we)}disconnectedCallback(){super.disconnectedCallback(),clearInterval(this._timer)}willUpdate(e){e.has("hass")&&this.hass&&!this._loadedAt&&!this._loading&&this._load()}async _load(){if(!(!this.hass||this._loading)){this._loading=!0;try{let[e,r,n]=await Promise.all([this.hass.callWS({type:"guida_tv/channels"}),this.hass.callWS({type:"guida_tv/programmes",day:"today"}),this.hass.callWS({type:"guida_tv/programmes",day:"tomorrow"})]),i=new Set;this._programmes=[...r,...n].filter(s=>{let c=`${s.channel_id}@${s.start}`;return i.has(c)?!1:(i.add(c),!0)}),this._days={today:r,tomorrow:n},this._channels=e,this._error=void 0,this._loadedAt=Date.now(),this._loadedDay=gt(new Date)}catch(e){this._error=e.code==="not_loaded"?"not_loaded":String(e.message??e),this._loadedAt=Date.now()-Zt+5*6e4,this._loadedDay=gt(new Date)}finally{this._loading=!1}}}get _language(){return this.hass?.locale?.language??this.hass?.language??"en"}_followed(e){let r=Mt(this._config?.followed_player),n=r?this.hass?.states[r]?.attributes.channel:null;return typeof n=="string"&&e.some(i=>i.name===n)?n:null}render(){if(!this.hass||!this._config)return l;let e=this._language;if(this._error)return h`<ha-card><div class="message">${this._error==="not_loaded"?g(e,"not_loaded"):this._error}</div></ha-card>`;if(!this._channels)return h`<ha-card><div class="message">${g(e,"loading")}</div></ha-card>`;let r=this._followed(this._channels),n=Nt(this._channels,r),i=!!this.hass.themes?.darkMode,s=this._view,c=this._channelId??n[0]?.id??null;return this._shownChannel=c,h`<ha-card class=${this._config.height?"fixed":""}>
      <div class="tabs" role="tablist" aria-label=${g(e,"views")}>
        ${L.map(a=>h`
          <button role="tab" class="tab ${a===s?"on":""}" aria-selected=${a===s?"true":"false"}
            @click=${()=>this._pickView(a)}>${g(e,a)}</button>`)}
      </div>
      ${s==="now"?Bt({channels:n,programmes:this._programmes,followed:r?n[0].id:null,now:this._now,dark:i,language:e,category:this._category,open:this._open,pickCategory:a=>{this._category=a,this._open=null},toggle:a=>{this._open=this._open===a?null:a},watch:this._watcher()}):Kt({channels:n,programmes:this._days[s],channelId:c,category:this._category,open:this._open,now:this._now,dark:i,language:e,pickChannel:a=>{this._channelId=a,this._category=null,this._open=null},pickCategory:a=>{this._category=a,this._open=null},toggle:a=>{this._open=this._open===a?null:a},jump:a=>this._scrollTo(`[data-section="${a}"]`)})}
    </ha-card>`}_watcher(){let e=this.hass,r=e?Ut(this._config?.followed_player,e.states):null;return!e||!r?null:n=>{e.callService("guida_tv","watch",{entity_id:r,channel:n}).catch(i=>{let s=i instanceof Error?i.message:i?.message??String(i);this.dispatchEvent(new CustomEvent("hass-notification",{detail:{message:s},bubbles:!0,composed:!0}))})}}_pickView(e){this._view=e,this._open=null}_scrollTo(e){let r=this.renderRoot.querySelector(".list"),n=r?.querySelector(e);!r||!n||(r.scrollTop=n.getBoundingClientRect().top-r.getBoundingClientRect().top+r.scrollTop)}updated(){if(this._view==="now"||!this._channels)return;let e=`${this._view}|${this._shownChannel}|${this._category}|${this._loadedAt}`;if(e===this._scrolled)return;this._scrolled=e;let r=this._view==="today"?jt(this._days.today,this._shownChannel,this._category,this._now):void 0;r?this._scrollTo(`[data-key="${T(r)}"]`):this.renderRoot.querySelector(".list")?.scrollTo({top:0})}static{this.styles=[v`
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
    `,Gt,qt]}};customElements.get("guida-tv-card")||customElements.define("guida-tv-card",ut);window.customCards=window.customCards??[];window.customCards.some(o=>o.type==="guida-tv-card")||window.customCards.push({type:"guida-tv-card",name:"Guida TV",description:"What is on now, today and tomorrow on the picked channels.",preview:!1});export{ut as GuidaTvCard};
