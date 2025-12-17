let form=document.getElementById("chat-form");
let input=document.getElementById("chat-input");
let messagesDiv=document.getElementById("messages");
var socket=io();
form.addEventListener("submit",function(e){
    e.preventDefault();
    if(input.value.trim()!=""){
        socket.emit("send_message",{message:input.value});
        input.value="";
    }
});
socket.on("receive_message",function(data){
    let msgDiv=document.createElement("div");
    msgDiv.classList.add("message");
    msgDiv.style.borderLeft="4px solid "+data.color;
    msgDiv.innerHTML=`<span class="user" style="color:${data.color}">${data.user}</span>: ${data.text}`;
    messagesDiv.appendChild(msgDiv);
    messagesDiv.scrollTop=messagesDiv.scrollHeight;
});