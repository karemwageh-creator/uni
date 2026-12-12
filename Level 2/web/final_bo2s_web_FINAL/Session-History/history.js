
function formatDuration(totalSeconds) {
  //math.floor() is like floor() in c++
const hours = Math.floor(totalSeconds / 3600); //total time from seconds to hours
const minutes = Math.floor((totalSeconds % 3600) / 60); // remaining seconds after floor turned into mins 
//totalSeconds % 3600 returns all the extra seconds that couldnt fit into correct hours (ex. 0.5 Hour) then is divided by 60 to convert to mins instead of hours

return hours + "h " + minutes + "m ";
}

// Each session contains( id, start_date, end_date, total_session_time, description )
const SESSIONS_KEY = "pomodoro:sessions";   // const = like C++ const

function readSessions() { // this func will return an array 
  const rawJsonTxt = localStorage.getItem(SESSIONS_KEY);  // the saved text
  if (!rawJsonTxt) {
    return [];                    // nothing saved yet
  } else {
    return JSON.parse(rawJsonTxt);  // text -> array of objects where each obj is a session
  }                         
}

function formatDate(isoString) {
  if(!isoString){
    return "Unknown"; //couldnt render date
  }else{
    const date = new Date(isoString);   // text -> Date object
                          //"en-US"-> date format type | we specify the year: "numeric" ect.. for all but leave out seconds is to have the date show everything but the seconds cos my format func does include seconds to show anyway if we left it empty it will show seconds like (1:30:00 PM)
    return date.toLocaleString( "en-US", { year: "numeric", month: "numeric", day: "numeric", hour: "numeric", minute: "2-digit" } );       // Date object -> clean format e.g. "12/7/2026, 11:30:00 AM"
  }
}


function saveSessions(allWithoutDeleted) {
  //saves the new arr in pmodoro:sessions as plain json text-> ( JSON.stringify(allWithoutDeleted) )
  localStorage.setItem(SESSIONS_KEY, JSON.stringify(allWithoutDeleted));
}

function deleteSession(targetId) {// makes a new arr with all the sessions but leaves out the deleted one
  const allSessions = readSessions();
  const allWithoutDeleted = [];

  for (let i = 0; i < allSessions.length; i++) {
    if (allSessions[i].id !== targetId) {
      allWithoutDeleted.push(allSessions[i]);
    }
  }

  saveSessions(allWithoutDeleted);
  displaySessions();
}


function displaySessions() {
  const list = document.getElementById("history-list");  // grab the div
  const summary = document.getElementById("history-summary"); // grab summary div
  list.innerHTML = ""; //clears all cards (this is for the delete func auto refreshes the page after deletion) wiipes everything so it can be redrawn cleanly from scratch so cards arent put on top of eachother (duplicates)
  
  const session = getOrderedSessions(readSessions());

  if (session.length === 0) {
    list.style.flexDirection = "column"; //changes flex direction so it displays verticaly instead of next to eachother so empty sessions text prompt is correctly shown

    const emptyMsg1 = document.createElement("p");
    emptyMsg1.textContent = "No sessions found...";

    const emptyMsg2 = document.createElement("p");
    emptyMsg2.textContent = "Start a Pomodoro session to see it here!";

    list.appendChild(emptyMsg1);
    list.appendChild(emptyMsg2);
    return;
  }
  list.style.flexDirection = ""; //returns flex direction to default after the text has been displayed

  
//------------------calculate total focus time to disp
let totalSeconds = 0;
  for (let i = 0; i < session.length; i++) { //loop goes over all sessions and sums up all session durations in seconds
               //Number() converts it into a number
    totalSeconds += Number(session[i].total_session_time);
  }
  summary.textContent = "Total Sessions"  + ": " + session.length + " | Total Focus Time: " + formatDuration(totalSeconds);
//------------------


  for (let i = 0; i < session.length; i++) { //loop thru the array of sessions
    
    const sessionCard = document.createElement("div"); //div card to hold all session data

    const title= document.createElement("h3");
    title.textContent= session[i].description;

    const duration= document.createElement("p");
    duration.textContent= "Duration: " + formatDuration(session[i].total_session_time);

    const start = document.createElement("p");
    start.textContent= "Started: " + formatDate(session[i].start_date);
   
    const end = document.createElement("p");
    end.textContent= "Ended: " + formatDate(session[i].end_date);


    
    
    sessionCard.appendChild(title);
    sessionCard.appendChild(duration);
    sessionCard.appendChild(start);
    sessionCard.appendChild(end);
    
    const deleteBtn = document.createElement("button");   // make a <button>

    deleteBtn.textContent = "Delete";                      // its label
    deleteBtn.className = "card-delete-btn";//gives the card delete button that was just made a class
    const idToDelete = session[i].id;

    deleteBtn.addEventListener( "click", function(){deleteSession(idToDelete)} );

    sessionCard.appendChild(deleteBtn);                    // put it inside the card
    

    list.appendChild(sessionCard);                     // put it inside the div we named list earlier
    
  }
}

function deleteAllHistory(){
  const confirmed = confirm("Are you sure you want to delete all session history?"); // Like asking a yes/no prompt before running destructive code
  if (!confirmed) {
    return; // exit function
  }else{
    localStorage.removeItem(SESSIONS_KEY); // deletes "pomodoro:sessions"
    displaySessions();                     // reloads the list (now empty)
  }
}

//------------------------------------------

let showNewestFirst = true; // true = reversed (newest first), false = normal order

function getOrderedSessions(sessionsArray) { //grabs the original and makes a copy of it and inverts it so the original isnt ruined
  const copy = sessionsArray.slice(); // Make a copy so we don't flip the original array in place (.slice makes a copy)
 //  if true means its new to old so we invert it & if false means its old to new so we display it like original which is old to new
  if (showNewestFirst) {
    copy.reverse(); // flips elements back-to-front like std::reverse() 
  }
  return copy; //return the list wether its been flipped or not
}

function toggleSortOrder() { //manages what the sort button says (showNewest or show oldest first)
  showNewestFirst = !showNewestFirst; //when button is clicked this toggles the show newest first from true -> false and vise versa

  const sortBtn = document.getElementById("sort-order-btn");
  if (showNewestFirst) {
    sortBtn.textContent = "Sort: Newest First";
  } else {
    sortBtn.textContent = "Sort: Oldest First";
  }

  displaySessions();
}

const sortBtn = document.getElementById("sort-order-btn");
sortBtn.addEventListener("click", toggleSortOrder);
//------------------------------------------------------------------'

const clearBtn = document.getElementById("clear-history-btn"); // Grab the button and place it in the clearBtn var
clearBtn.addEventListener("click", deleteAllHistory); //addEventListener -> monitors the clearBtn so when its clicked it calls the func deleteAllHistory

displaySessions();   // run it when the page loads


