// Test double served only by qa_server.py. It never contacts Firebase.
(function(){
  window.QA_ERRORS=[];
  const report = (kind,message) => { window.QA_ERRORS.push({kind,message}); fetch('/__qa/report',{method:'POST',body:JSON.stringify({page:location.pathname,kind,message})}); };
  window.addEventListener('error',e => { if(e.message) report('error',e.message); });
  window.addEventListener('unhandledrejection',e => report('rejection',String(e.reason?.message || e.reason)));
  const params=new URL(location.href).searchParams;
  const uid=()=>params.get('qa-user') || localStorage.getItem('__qa_uid') || 'qa-user';
  window.AG_SIGN_IN_WAYS=(params.get('qa-ways')||'google').split(',');
  // qa-new=google|email|phone: signed out at first, then a brand-new person comes in that way.
  const fresh=params.get('qa-new');let listener,person=null;
  const known=()=>sessionStorage.getItem('__qaSignedOut_'+uid()) ? null : {uid:uid(),emailVerified:true,email:params.get('qa-role')==='guest' ? 'qa.guest@example.test' : OWNER_EMAIL};
  const come=(way,data)=>{person={uid:uid(),email:'',emailVerified:false,phoneNumber:null,displayName:null,providerData:[{providerId:way}],reload:async()=>{person.emailVerified=!!window.QA_MAIL_OPENED;},getIdToken:async()=>'x',sendEmailVerification:async()=>{window.QA_MAILS=(window.QA_MAILS||0)+1;},...data};auth.currentUser=person;listener(person);return {user:person};};
  const fail=code=>{throw Object.assign(new Error(code),{code});};
  const auth={currentUser:null,onAuthStateChanged(fn){listener=fn;const wait=+localStorage.getItem('__qaDelay')||0;(wait?f=>setTimeout(f,wait):queueMicrotask)(()=>fn(fresh?null:known()));},
    signOut:async()=>{sessionStorage.setItem('__qaSignedOut_'+uid(),'true');if(fresh){person=null;listener(null);}},
    signInWithPopup:async()=>{if(fresh)return come('google.com',{email:params.get('qa-email')||'new.reader@example.test',emailVerified:true,displayName:'নতুন পাঠক'});sessionStorage.removeItem('__qaSignedOut_'+uid());if(window.Visitor?.on)listener(known());else location.reload();},
    createUserWithEmailAndPassword:async(email)=>email==='used@example.test'?fail('auth/email-already-in-use'):come('password',{email}),
    signInWithEmailAndPassword:async(email,pass)=>pass==='wrong-pass'?fail('auth/invalid-credential'):come('password',{email,emailVerified:true}),
    sendPasswordResetEmail:async()=>{window.QA_RESETS=(window.QA_RESETS||0)+1;},
    signInWithPhoneNumber:async n=>{window.QA_SMS=n;return {confirm:async code=>code==='123456'?come('phone',{phoneNumber:n}):fail('auth/invalid-verification-code')};}};
  function snapshot(id,data){return {id,exists:!!data,data:()=>({...data,updatedAt:{toMillis:()=>data?.__time || 0}})};}
  const watchers=[];const told=()=>watchers.forEach(f=>f());
  function ref(path){return {
    collection:name=>ref(path+'/'+name), doc:id=>ref(path+'/'+id),
    get:async()=>{
      const wait=+localStorage.getItem('__qaDelay')||0;if(wait)await new Promise(r=>setTimeout(r,wait));
      if(localStorage.getItem('__qaOffline')) throw new Error('Simulated offline connection');
      const memory=JSON.parse(localStorage.getItem('__qaCloud') || '{}');
      const entries=Object.entries(memory).filter(([k])=>k.startsWith(path+'/') && k.slice(path.length+1).indexOf('/')===-1).map(([k,v])=>snapshot(k.split('/').pop(),v));
      return {...snapshot(path.split('/').pop(),memory[path]),docs:entries};
    },
    set:async (data,options)=>{if(localStorage.getItem('__qaFailPart')&&path.includes('/progress/gre-big-book--'))throw new Error('Simulated part upload failure');if(localStorage.getItem('__qaOffline'))throw new Error('Simulated offline connection');const memory=JSON.parse(localStorage.getItem('__qaCloud') || '{}');memory[path]={...(options&&options.merge?memory[path]:{}),...data,__time:Date.now()};localStorage.setItem('__qaCloud',JSON.stringify(memory));},
    update:async data=>{const memory=JSON.parse(localStorage.getItem('__qaCloud') || '{}');memory[path]={...memory[path],...data};localStorage.setItem('__qaCloud',JSON.stringify(memory));told();},delete:async()=>{const memory=JSON.parse(localStorage.getItem('__qaCloud') || '{}');delete memory[path];localStorage.setItem('__qaCloud',JSON.stringify(memory));told();},onSnapshot(fn){const show=()=>{const memory=JSON.parse(localStorage.getItem('__qaCloud') || '{}');const docs=Object.entries(memory).filter(([k])=>k.startsWith(path+'/') && !k.slice(path.length+1).includes('/')).map(([k,v])=>snapshot(k.split('/').pop(),v));fn({empty:!docs.length,forEach:cb=>docs.forEach(cb)});};watchers.push(show);show();return ()=>{};}
  };}
  window.firebase={apps:[],initializeApp(){this.apps.push({});},auth:()=>auth,firestore:()=>ref('')};
  firebase.auth.GoogleAuthProvider=function(){};firebase.auth.RecaptchaVerifier=function(){this.clear=()=>{};};
  firebase.firestore.FieldValue={serverTimestamp:()=>Date.now(),increment:n=>n};
})();
