"""Chapter 6, design, diagrams, and screens."""

from styles import add_figure, body, bullet, caption, chapter_title, heading


def _fig(document, path, text, width=6.3):
    add_figure(document, path, width=width)
    caption(document, text)


def add_chapter_6(document, figures):
    chapter_title(document, 6, "DETAILED DESIGN AND ARCHITECTURE")
    heading(document, "6.1 System Architecture", 1)
    heading(document, "6.1.1 Architecture Design Approach", 2)
    body(
        document,
        "The system is partitioned by who is allowed to decide. The phone decides what a tap means, which place name matched, and which path to draw. The campus service decides which handbook passage is relevant and how a model may phrase it. The stores decide what is true. A language model is not a store.",
    )
    body(
        document,
        "One database for chat transcripts and official student rows would have mixed a private mobile account with records an administrator edits. Calling the model directly from Flutter was rejected because the key would ship inside the application. One router for indoors and outdoors was rejected because outdoor nodes are latitude and longitude and indoor nodes are local metres on a floor.",
    )
    heading(document, "6.1.2 Architecture Design", 2)
    body(
        document,
        "Figure 6.1 shows four bands. The Flutter application paints screens and holds the session. The on-phone layer classifies utterances and runs the routers. The FastAPI service exposes records, places, indoor maps, chat, and admin operations. Beneath it sit Firebase, Cloud Firestore, Groq, and the public map used only off campus. The phone never receives the model key. The service never paints a route.",
    )
    _fig(document, figures["architecture"], "Figure 6.1: Overall system architecture of AICC")
    heading(document, "6.1.3 Subsystem Architecture", 2)
    body(
        document,
        "The student shell handles navigation, theme, and session. UniBot classifies, calls chat, and speaks. The floor map owns rooms, A*, and the voice steps. The admin console edits students, teachers, broadcasts, and places. The campus service validates, retrieves, and checks the administrator. Figure 6.2 draws the same split as components.",
    )
    heading(document, "6.2 Detailed System Design", 1)
    heading(document, "6.2.1 Classification", 2)
    body(document, "AICC is a client-server mobile system with an authored navigation graph. It is not a trained locator and not a fine-tuned policy model.")
    heading(document, "6.2.2 Definition", 2)
    body(
        document,
        "The system is the Android application, the FastAPI service, the Firebase project used for accounts and chat, and the Cloud Firestore project used for academic records.",
    )
    heading(document, "6.2.3 Responsibilities", 2)
    bullet(document, "Authenticate the student and open the correct shell.")
    bullet(document, "Show academic facts from the student document.")
    bullet(document, "Answer from a place list or from handbook passages.")
    bullet(document, "Compute and speak an indoor route.")
    bullet(document, "Let an administrator update the records the student will read next.")
    heading(document, "6.2.4 Constraints", 2)
    body(
        document,
        "The model may not invent attendance, CGPA, document status, or a coordinate. An indoor edge exists only when it was drawn. Registration numbers must match the department code.",
    )
    heading(document, "6.2.5 Composition", 2)
    body(
        document,
        "The application is composed of the shell, home, UniBot, maps, teachers, notices, and the admin console. The service is composed of student, course, document, chat, place, indoor, and admin routers.",
    )
    heading(document, "6.2.6 Uses/Interactions", 2)
    body(
        document,
        "The student interacts through the phone. The phone calls Firebase and the campus service. The service reads and writes Firestore and calls Groq. An administrator uses the same phone with a different shell.",
    )
    heading(document, "6.2.7 Resources", 2)
    body(
        document,
        "Resources are the Android device, the hosted Python process, the Firebase project, the Firestore academic project, the handbook file, and the floor graph produced from the CAD drawing.",
    )
    heading(document, "6.2.8 Processing", 2)
    body(
        document,
        "A dashboard load reads the registration number and the courses for the current semester. A place question matches the local list. An open question posts the text. A direction request runs A* and then the voice guide. An administrator save writes a document that the next fetch will read.",
    )
    heading(document, "6.2.9 Interface/Exports", 2)
    body(
        document,
        "The service exports JSON over HTTPS. The phone exports nothing to other applications except an off-campus walking link. Fee challans and roll slips are opened from the stored file address when the status is ready.",
    )
    heading(document, "6.2.10 Detailed Subsystem Design", 2)

    heading(document, "6.2.10.1 Component Diagram", 1)
    body(document, "Figure 6.2 names the parts inside the application and inside the service. A widget does not call Groq. A router does not draw the map.")
    _fig(document, figures["component"], "Figure 6.2: Component diagram")

    heading(document, "6.2.10.2 Data Flow Diagram", 1)
    body(
        document,
        "Figure 6.3 is the context diagram. The student sends a question or a location and receives an answer or a route. The administrator sends places and notices. The stores sit beside the process. Figure 6.4 opens that process. Sign-in uses accounts. The dashboard uses the student record. The assistant uses the handbook. Navigation uses the map graph. An admin update writes the student record.",
    )
    _fig(document, figures["dfd0"], "Figure 6.3: Data flow diagram, level 0 (context diagram)")
    _fig(document, figures["dfd1"], "Figure 6.4: Data flow diagram, level 1")

    heading(document, "6.2.10.3 Entity Relationship Diagram", 1)
    body(
        document,
        "Figure 6.5 shows the main entities. A student has many courses, documents, and notices. A place is what a question can point at. An application user owns chat sessions. A building holds the indoor graph. Academic rows and chat transcripts are not the same entity.",
    )
    _fig(document, figures["er"], "Figure 6.5: Entity relationship diagram", width=6.4)

    heading(document, "6.2.10.4 Database Diagram", 1)
    body(
        document,
        "Figure 6.6 is the core backend used by the application project: accounts, chat, faculty, places, activity, and indoor maps. Figure 6.7 is the academic data service. The Firestore document id is the registration number. Courses, documents, and notifications are nested under that student.",
    )
    _fig(document, figures["db_core"], "Figure 6.6: Database diagram: core backend")
    _fig(document, figures["db_fs"], "Figure 6.7: Database diagram: academic data service (Cloud Firestore)")

    heading(document, "6.2.10.5 Class Diagram", 1)
    body(
        document,
        "Figure 6.8 shows the core modules that sign the student in, load the record, and classify a question. Figure 6.9 shows the indoor model: a building owns floors, a floor owns rooms and nodes, and the router reads costs for stairs and the lift. Figure 6.10 shows the shapes the data service accepts. The registration number is the document id.",
    )
    _fig(document, figures["class_core"], "Figure 6.8: Class diagram: core app modules")
    _fig(document, figures["class_nav"], "Figure 6.9: Class diagram: indoor navigation", width=6.4)
    _fig(document, figures["class_data"], "Figure 6.10: Class diagram: data service models")

    heading(document, "6.2.10.6 Sequence Diagram", 1)
    body(document, "Figure 6.11 is student login. The screen asks Firebase for a credential, the session loads the role and the student row, and Home opens. An administrator credential opens the admin shell instead.")
    _fig(document, figures["seq_login"], "Figure 6.11: Sequence diagram: student login", width=6.4)
    body(document, "Figure 6.12 is a question. A known place returns a card on the phone. A follow-up that is not a place name goes to the service, which reads handbook passages and returns a short answer. The model does not see the task of inventing a library hour.")
    _fig(document, figures["seq_ai"], "Figure 6.12: Sequence diagram: asking the AI assistant", width=6.4)
    body(document, "Figure 6.13 is navigation. The student picks a room. The router returns a path. The voice guide speaks the next step.")
    _fig(document, figures["seq_nav"], "Figure 6.13: Sequence diagram: navigation with the voice guide", width=6.4)
    body(document, "Figure 6.14 opens a fee challan. The file is shown only when Firestore says the status is ready and a file address exists.")
    _fig(document, figures["seq_fee"], "Figure 6.14: Sequence diagram: opening a fee challan", width=6.4)
    body(document, "Figure 6.15 is an administrator edit. The service checks the registration pattern and the department code, then writes the student document.")
    _fig(document, figures["seq_admin"], "Figure 6.15: Sequence diagram: administrator updates a student record", width=6.4)

    heading(document, "6.2.10.7 Activity Diagram", 1)
    body(
        document,
        "Figure 6.16 is the assistant, for typed text and for a transcript of speech. The same path runs after voice recognition. A known place stops early. Otherwise the service retrieves passages and the reply stays inside them. Figure 6.17 is the indoor guide. The start is a chosen node or a QR code. Stair preference changes the cost. It does not remove the lift.",
    )
    _fig(document, figures["act_ai"], "Figure 6.16: Activity diagram: AI assistant (text and voice)", width=5.6)
    _fig(document, figures["act_nav"], "Figure 6.17: Activity diagram: indoor navigation with the voice directions guide", width=5.6)

    heading(document, "6.2.10.8 State Machine Diagram", 1)
    body(
        document,
        "Figure 6.18 is the application session. Signed out leads to the student home or, for an administrator, to the admin shell. Figure 6.19 is teacher availability as stored hours, not a live tracker. Figure 6.20 is a document. The file opens only in the ready state.",
    )
    _fig(document, figures["state_session"], "Figure 6.18: State machine diagram: application session")
    _fig(document, figures["state_teacher"], "Figure 6.19: State machine diagram: teacher availability")
    _fig(document, figures["state_doc"], "Figure 6.20: State machine diagram: document status")

    heading(document, "6.2.10.9 Deployment Diagram", 1)
    body(
        document,
        "Figure 6.21 places the Flutter application on the Android phone, the API on the hosted Python service, academic documents in Cloud Firestore, and accounts, chat, and places in the Firebase project. Groq is called by the service. Google Maps is used only off campus.",
    )
    _fig(document, figures["deploy"], "Figure 6.21: Deployment diagram")

    body(
        document,
        "The phone screens are not drawn in this chapter. Each one has an empty box in Chapter 8 so the real screenshot from the running app can be pasted in.",
    )
