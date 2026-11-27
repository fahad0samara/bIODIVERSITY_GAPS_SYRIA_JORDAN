
darwinApp.controller('ModalInstanceCtrl', function ($scope, $modalInstance, items, DarwinFactory, $location, $http, $translate, $timeout,  $anchorScroll, collection_by_url, tmhDynamicLocale) {

  $scope.items = items;
  $scope.ctrl={};

 $scope.collection_by_url=collection_by_url;

   $scope.getCallingDomain=function()
  {
  
    return $location.host()
  };
  
  $scope.getStableIdentifierUrl= function()
  {
    var returned="";
	
    if ($scope.getCallingDomain()=="darwinweb.africamuseum.be")
    {
        returned="https://"+$scope.getCallingDomain()+"/uri/object/"+ $scope.ctrl.id_spec_tmp;
    }

    return returned;
  };
  
   $scope.ctrl.setLanguage = function(code) {
       $scope.ctrl.language=code;
       $translate.use($scope.ctrl.language);

        tmhDynamicLocale.set($scope.ctrl.language);
        
    };
 
  $scope.cancel = function () {
    $modalInstance.dismiss('cancel');
  };
  
  $scope.closeModal = function(){
       
       $modalInstance.close();
       $scope.$emit('detail_closed');
    }
       
       $scope.splitSQLToArray=function(str)
       {
            return str.replace(/({\"|\"})/g,'').split('","');
       };
       
       $scope.assign=function(obj, keyPath, value) {
           lastKeyIndex = keyPath.length-1;
           for (var i = 0; i < lastKeyIndex; ++ i) {
             key = keyPath[i];
             if (!(key in obj))
               obj[key] = {}
             obj = obj[key];
           }
           obj[keyPath[lastKeyIndex]] = value;
           return obj;
        }
       
        $scope.getSpecimen=function(num)
       {
            DarwinFactory.getSpecimen(num).then(
                function(response)
                {
                    $scope.specimen=response;
          
                }
            );
            
           
       }       

       if($scope.items.length>=1)
       {
     
			////console.log("try 1");
			////console.log($scope.items);
             //languages
             
              $scope.ctrl.language = 'en';
              $scope.ctrl.languages = ['en', 'nl', 'fr'];
              $scope.ctrl.updateLanguage = function() {
                $translate.use($scope.ctrl.language);
            };
            $scope.ctrl.id_spec_tmp=$scope.items[0];
            $scope.getSpecimen($scope.ctrl.id_spec_tmp);
             if($location.host()=="193.190.223.5")
             {
                 $scope.page_specimen="http://193.190.223.5/collections/browsecollections/naturalsciences/biology/"+ $scope.collection_by_url+"/darwin_specimen?uuid_spec="+$scope.ctrl.id_spec_tmp;
             }
             else
             {
                $scope.page_specimen="page_specimen/"+$scope.ctrl.id_spec_tmp;
             }
                      
          
       }
});

darwinApp.controller('darwin-detail-controller', function($scope,  DarwinFactory, $location, $http, $translate, $timeout, tmhDynamicLocale)
{
	console.log("init");
    $scope.ctrl={};
    $scope.collapseMap=true;
    $scope.specimen={};
    $scope.specimen.geoJSON="";
	
    $scope.goMap=false;
    $scope.specimen.image_obj={};
	$scope.url_prefix="./dw_public/ws/ws.php?";
	$scope.url_test_virtual_col="https://virtualcol.africamuseum.be/proxy_iiif/collective_access_html.php";
	$scope.url_virtual_col="https://virtualcol.africamuseum.be/proxy_iiif/collective_access_html.php?uuid=";
	$scope.url_virtual_col_complete="";
	$scope.url_virtual_col_iiif="https://virtualcol.africamuseum.be/proxy_iiif/collective_access_iiif.php?uuid=";
	$scope.url_virtual_col_iiif_complete="";
	$scope.url_iiif_info_url="";
	$scope.url_iiif_info_current="";
	$scope.url_frame_current="";
	$scope.url_iiif_info_list=Array();
	//$scope.url_iiif_info_list_thumbnails=Array();
	
	$scope.iiif_thumbnail_size=300;
	$scope.show_image=false;
	$scope.frame=false;
	$scope.uuid="";
	
	 $scope.related_specimens_all=Array();
	$scope.related_specimens_forward=new Array();
	$scope.related_specimens_reverse=new Array();
	$scope.orthanc_iiif=Array();
	$scope.orthanc_iiif_info_json=Array();
	$scope.url_related="./specimen_detail.html?";
	
	
       var path=$location.path();
       path=path.match(/[^\/]+/g);
       
       $scope.ctrl.setLanguage = function(code) {
       $scope.ctrl.language=code;
       $translate.use($scope.ctrl.language);

            tmhDynamicLocale.set($scope.ctrl.language);
        
        };
		
	  $scope.getUuid_simple=function(num)
		{
			 DarwinFactory.getUuid(num).then(
				function(response)
                {
					//console.log(response);
					var tmp=response;
					$scope.ctrl.id_spec_tmp=tmp.uuid;
					$scope.uuid=tmp.uuid;
					
				}
			);
		
		}		
		
	  $scope.getUuid=function(num)
		{
			 DarwinFactory.getUuid(num).then(
				function(response)
                {
					//console.log(response);
					var tmp=response;
					$scope.ctrl.id_spec_tmp=tmp.uuid;
					$scope.uuid=tmp.uuid;
					$scope.getSpecimen(tmp.uuid);
				}
			);
		
		}	
        
       $scope.getSpecimen=function(num, mode)
       {
			//////console.log("call");
		    //////console.log(num);
            DarwinFactory.getSpecimen(num, mode).then(
                function(response)
                {
			
                    $scope.specimen=response;
					console.log($scope.specimen);
					$scope.uuid=$scope.specimen.uuid;
					console.log($scope.uuid);
					if(!angular.isUndefined($scope.specimen.latitude)&& !angular.isUndefined($scope.specimen.longitude))
					{
						if($scope.specimen.latitude !==null&& $scope.specimen.longitude!==null )
						{
							$scope.createGeoJSON($scope.specimen.latitude,$scope.specimen.longitude );
							 $scope.goMap=true;
							 
						}
						
					}
					if($scope.specimen.taxon_name.toLowerCase()=="null")
					{
						$scope.specimen.taxon_name="";
					}
					$scope.setImageUrl();
                   
                }
            );
            
           
       }
	   
	   
	   //ORTHANC
	   
	   
	$scope.build_orthanc_query=function(p_url, p_type, p_level, p_query, p_success)
	{
		console.log("build_orthanc_query_called");
		var data={}
		data["Level"]=p_level;
		data["Expand"]=true;
		data["Limit"]=100;
		data["Full"]=true;
		for (var k in p_query)
		{			
			data[k]=p_query[k];			
		}
		console.log(data);
		/*data = Object.assign({}, data, p_query);
		*/
		
		console.log(p_url);
		 return $.ajax({
				url: p_url,
				type: p_type,
				data: JSON.stringify(data),
				dataType: "json",
				success: p_success,
				
			});

	}

	$scope.parse_instance=function(base_url, url_inst_tag, p_serie)
	{
		$scope.build_orthanc_query(
							url_inst_tag, 
							"GET",
							"Instance", 
							{},
							function( result ) {
								console.log(result);
								if("0008,0016" in result)
								{
									var sop_class_tag=result["0008,0016"];
									
									console.log(sop_class_tag);
									var sop_class=sop_class_tag["Value"];
									console.log(sop_class);
									if(sop_class=="1.2.840.10008.5.1.4.1.1.77.1.6"||sop_class=="1.2.840.10008.5.1.4.1.1.7"||sop_class=="1.2.840.10008.5.1.4.1.1.77.1.4")
									{
										console.log("try to get manifest");
										console.log("serie=");
										console.log(p_serie);
										if(base_url.substr(base_url.length -1)!="/")
										{
											base_url=base_url+"/"
										}
										var url_manifest=base_url+"wsi/iiif/series/"+p_serie+"/manifest.json";
										console.log(url_manifest);
										$scope.orthanc_iiif_info_json.push(url_manifest);
										console.log("debug_orthanc2");
										console.log($scope.orthanc_iiif_info_json);
										document.dispatchEvent(new CustomEvent('orthanc_updated', {
											detail: $scope.orthanc_iiif_info_json
										}));
																				
									}
								}
							});
	}

	$scope.find_root_iiif=function(base_url, p_sop, p_serie)
	{
		var query={"Query":{"SOPInstanceUID":p_sop}};
		
		var url_orthanc_find=base_url+"/tools/find";
		$scope.build_orthanc_query(
							url_orthanc_find, 
							"POST",
							"Instance", 
							query,
							function( result ) {
								console.log(result);
								for(var i=0; i<result.length;i++)
								{
									var inst_id=result[i]["ID"];
									console.log(inst_id);
									var url_inst_tag=base_url+"/instances/"+inst_id+"/tags";
									console.log(url_inst_tag);
									$scope.parse_instance(base_url, url_inst_tag, p_serie);
								}
							}
							);
	}
	
	
	$scope.parse_orthanc_instance=function(url_instance, base_url, p_serie)
	{
			$scope.build_orthanc_query(
					url_instance, 
							"GET",
							"", 
							{},
							function( result ) {
								console.log(result);
								/*if("0008,0016" in result)
								{
									var sop_class_tag=result["0008,0016"];
									console.log(url_instance);
									console.log(sop_class_tag);
									var sop_class=sop_class_tag["Value"];
									console.log(sop_class);
								}*/
								if("MainDicomTags" in result)
								{
									var main_sop_inst=result["MainDicomTags"]["SOPInstanceUID"];
									
									var inst_id=result["MainDicomTags"]["InstanceNumber"];
									if(inst_id==1)
									{
										console.log(main_sop_inst);
										$scope.find_root_iiif(base_url, main_sop_inst, p_serie);
									}
								}
							});
	}
							
		$scope.get_orthanc_2d_series=function(url_series_id, base_url, p_serie)
		{
			
			$scope.build_orthanc_query(
				url_series_id, 
								"GET",
								"", 
								{},
								function( result ) {
									console.log(result);
									if("Instances" in result)
									{
										for(var i=0;i<result["Instances"].length;i++)
										{
											var inst_id=result["Instances"][i];
											//console.log("inst_id");
											//console.log(inst_id);
											var url_inst=base_url+"/instances/"+inst_id;
											console.log(url_inst);
											$scope.parse_orthanc_instance(url_inst,base_url, p_serie);
											
										}
									}
								}
							);
		}
	
	
		$scope.get_orthanc_2d_studies=function(url_series_find, base_url)
		{
			console.log(url_series_find)
			$scope.build_orthanc_query(
								url_series_find, 
								"GET",
								"Study", 
								{},
								function( result ) {
									console.log("serie");
									console.log(result);
									
									for(var i=0; i<result.length; i++)
									{
										if("ID" in result[i])
										{
											var serie_id=result[i]["ID"];
											console.log(serie_id);
											var url_series_id=base_url+"/series/"+serie_id;
											console.log(url_series_id);
											$scope.get_orthanc_2d_series(url_series_id, base_url, serie_id);
											
										}
									}
									
									
									
								});
		}

		$scope.get_orthanc_patient_links_2d=function(base_url, p_uuid)
					{
						console.log(p_uuid);	
						var url_orthanc_find=base_url+"/tools/find";
						var aux={};
						aux["Query"]={}
						var metadata_query={};
						metadata_query["DarwinUUID"]=p_uuid;
						aux["MetadataQuery"]=metadata_query;
						$scope.build_orthanc_query(
							url_orthanc_find, 
							"POST",
							"Patient", 
							aux,
							function( result ) {
								console.log("first query");
								 console.log(result);
								  if(result!==null)
								  {
									  	
									  for(var i=0; i<result.length;i++)
									  {
										   var tmp=result[i];
										   console.log(tmp);
										   if("ID" in tmp)
										   {
											  console.log("patient_id");
											  console.log( tmp["ID"]);
											  if("Studies" in tmp)
											  {
												  for(var j=0; j<tmp["Studies"].length; j++)
												  {
													  console.log("study_found");
													  var study_id=tmp["Studies"][j];
													  var url_study_to_series=base_url+"/studies/"+study_id+"/series";
													  $scope.get_orthanc_2d_studies(url_study_to_series, base_url);
													  console.log(study_id);
												  }
											  }
											  
											 
										   }
									  }
									  
									  
								  }
								}
							);
						
						
					}

		$scope.process_orthanc_iiif=function(p_list)
		{					
				for(var i=0; i<p_list.length; i++)
				{
					var tmp=p_list[i];
					$scope.get_orthanc_patient_links_2d(tmp, uuid);
					
				}		
		}

		$scope.get_orthanc_iiif=function(p_uuid)
		{
			
			var urlTmp=$scope.url_prefix+"operation=get_orthanc_iiif&uuid="+p_uuid;
			  return $http.get(urlTmp)
                   	 .then(function(response) {

                   	 var related_iiif_orthanc = response.data;	
					 var tmp_urls=Array();
					 for(var i=0;i< related_iiif_orthanc.length;i++)
					 {						 
						 $scope.orthanc_iiif.push(related_iiif_orthanc[i]);
						 if("url" in related_iiif_orthanc[i] )
						 {
							 tmp_urls.push(related_iiif_orthanc[i]["url"]);
							 
						 }
						
					 }	
console.log("debug_orthanc");
						console.log(tmp_urls);
						 $scope.process_orthanc_iiif(tmp_urls);
                   });
			
	   }

	   //END ORTHANC			
       

     $scope.collapseMapSwitch=function()
     {
        $scope.collapseMap=!$scope.collapseMap;
     }
     
     
     

     
     $scope.createGeoJSON=function(tmpLatitude,tmpLongitude)
    {
       
        //alert(length);
        var i=0;
        var featureMain='{ "type": "FeatureCollection","features": [';

            
            var tmpFeature='{ "type": "Feature","geometry": {"type": "Point", "coordinates": [';
            
            
            //attention croisement de coordonÃ©nes json OpenLayers 
            var latitude=tmpLongitude;
            var longitude=tmpLatitude;
           
            tmpFeature=tmpFeature+latitude+", "+longitude;
            tmpFeature=tmpFeature+']},"properties": {';
            tmpFeature=tmpFeature+'}';
            tmpFeature=tmpFeature+'}';
            

            featureMain=featureMain+tmpFeature;
        
        //totalItems=items[0].full_count;
         featureMain=featureMain+']}';
         $scope.specimen.geoJSON=featureMain;
    };
    
  $scope.getCallingDomain=function()
  {
  
    return $location.host()
  };
  
  $scope.getStableIdentifierUrl= function()
  {
    var returned="";
	
    if ($scope.getCallingDomain()=="darwin.naturalsciences.be")
    {
        returned="https://"+$scope.getCallingDomain()+"/uri/object/"+ $scope.ctrl.id_spec_tmp;
    }
	//////console.log(returned);
    return returned;
  };
  
  $scope.getStableIdentifierUrlHTML= function()
  {
    var returned="";
    if ($scope.getCallingDomain()=="darwin.naturalsciences.be")
    {
        returned="<b>Stable CETAF identifier (permalink): </b> https://"+$scope.getCallingDomain()+"/object/"+ $scope.ctrl.id_spec_tmp;
    }
    return returned;
  };
  
  $scope.getImageUrl= function()
  {
	  
	  return $scope.url_virtual_col_complete;
  }
  
  $scope.getIIIFUrl= function()
  {
	  
	  return $scope.url_virtual_col_iiif_complete;
  }
  
  
   $scope.parse_json = function(tmp) {
		console.log(tmp);
		if(tmp!==undefined)
		{
			return JSON.parse(tmp);
		}
		else
		{
			return {};
		}
    }
  
   $scope.get_related_specimens=function()
  {
	  console.log("call_detail");
	  var urlTmp= $scope.url_prefix+"operation=get_related_specimens&uuid="+ $scope.uuid;
	  return $http.get(urlTmp)
                   	 .then(function(response) {

                   	 var related_specimens = response.data;
					 var previous_level=0;
					 for(var i=0;i< related_specimens.length;i++)
					 {
						 related_specimens[i].previous_level=previous_level;
						 if(related_specimens[i].previous_level<related_specimens[i].level)
						 {							 
							 related_specimens[i].layout="increase";
						 }
						 else if(related_specimens[i].previous_level==related_specimens[i].level)
						 {							 
							 related_specimens[i].layout="keep";
						 }
						 else if(related_specimens[i].previous_level>related_specimens[i].level)
						 {							 
							 related_specimens[i].layout="decrease";
						 }
						 $scope.related_specimens_all.push(related_specimens[i]);
						 previous_level=related_specimens[i].level;
						 
					 }	 
					 
					 
                   });
	  
  }
  
  $scope.setImageUrl= function()
  {
    
    if ($scope.getCallingDomain()=="darwin.naturalsciences.be")
    {
        
		var uuid=$scope.ctrl.id_spec_tmp;
		var base_url=$scope.url_test_virtual_col;
		console.log($scope.specimen.urls_iiif_info);
		if($scope.specimen.urls_iiif_info.length>0)
		{
			var list_tmp=$scope.specimen.urls_iiif_info.split("|");
			console.log(list_tmp);
			for(var i=0; i<list_tmp.length; i++)
			{
				var tmp=list_tmp[i].replace("/info.json","/full/!"+$scope.iiif_thumbnail_size.toString()+","+$scope.iiif_thumbnail_size.toString()+"/0/default.jpg");
				$scope.url_iiif_info_list.push({'url':list_tmp[i], "thum":tmp});
			}
			console.log($scope.url_iiif_info_list);
		}
		
		
		$.ajax({
			  url  : base_url,
			  type : 'get',
			  data : {"uuid":uuid},
			  error :function (xhr, ajaxOptions, thrownError){
						if(xhr.status==404) 
						{
							
							$scope.show_image=false;
							
						}
					},
			}).done(
				function() {
				 
				  $scope.url_virtual_col_complete=$scope.url_virtual_col+$scope.ctrl.id_spec_tmp;
				  $scope.url_virtual_col_iiif_complete=$scope.url_virtual_col_iiif+$scope.ctrl.id_spec_tmp;
				  console.log( $scope.url_virtual_col_complete.length);
				  if( $scope.url_virtual_col_complete.length>0)
				  {				  
				  //////console.log("TRUE");
					$scope.show_image=true;
				  }
				  else
				  {
				  				  //////console.log("FALSE");
					$scope.show_image=false;
				  }
				  $scope.$apply();
				}
			);
    }
    
  };
  
  $scope.add_iiif_info=function(p_url)
	{
		
		$scope.url_iiif_info_current=p_url;
		
	}
	
	 $scope.add_frame_info=function(p_url)
	{
		
		$scope.url_frame_current=p_url;
		
	}

   var lang=DarwinFactory.getHTTPParam("lang");
   var uuid=DarwinFactory.getHTTPParam("uuid");
   var code_display=DarwinFactory.getHTTPParam("code_display");
   var id=-1;
   var go_id=false;
   console.log("uuid");
   console.log(uuid);
   if(uuid===null)
   {
	uuid="";
   }
   if(uuid.length==0)
   {
	id=DarwinFactory.getHTTPParam("id");
	if(id.length>0)
	{

		go_id=true;
	}
	else if(code_display!="")
	{
		 $scope.getUuid(code_display);
	}
   }

   if(go_id)
   {
		$scope.ctrl.id=id;
		 $scope.getSpecimen($scope.ctrl.id, "id");
   }
   else if(uuid!="")
   {
		$scope.ctrl.id_spec_tmp=uuid;
		$scope.uuid=uuid;
         $scope.getSpecimen($scope.ctrl.id_spec_tmp, "uuid");
		 
   }
   else
   {
	  
	   var url=window.location.href;
	   var uuid="";
	   var id="";
	   var  re = /(\/uuid\/)([^\/]+)/.exec(url);
		
		if(re!==null)
		{
			
			var uuid=re[2];
			 var check_uuid=/^[0-9a-f]{8}-[0-9a-f]{4}-[0-5][0-9a-f]{3}-[089ab][0-9a-f]{3}-[0-9a-f]{12}$/i.test(uuid);
			 if(check_uuid)
			   {
					$scope.ctrl.id_spec_tmp=uuid;
					$scope.uuid=uuid;
				   $scope.getSpecimen($scope.ctrl.id_spec_tmp, "uuid");
			   }
			
		}
		else
		{
			re = /(\/id\/)([^\/]+)/.exec(url);
			if(re!==null)
			{
				
				 var id=re[2];
				 var check_uuid=/[0-9]+/.test(id);
				 if(check_uuid)
			    {
					$scope.ctrl.id=id;
					
				   $scope.getSpecimen($scope.ctrl.id, "id");
			    }
				
			}
			
		}
	   /*var elems=url.split("/");
	   if(elems.length>1)
	   {
			
			   var uuid=elems[elems.length-1];
			   
			   var check_uuid=/^[0-9a-f]{8}-[0-9a-f]{4}-[0-5][0-9a-f]{3}-[089ab][0-9a-f]{3}-[0-9a-f]{12}$/i.test(uuid);
			   if(check_uuid)
			   {
					$scope.ctrl.id_spec_tmp=uuid;
				   $scope.getSpecimen($scope.ctrl.id_spec_tmp);
			   }
		}*/
		
   }	   
   if(lang=="")
   {
		lang="en";
   }
   var p_frame=DarwinFactory.getHTTPParam("frame");
   if(p_frame=="true")
   {
	  $scope.frame=true;
   }
   $scope.ctrl.language = lang;
   $scope.ctrl.languages = ['en', 'nl', 'fr'];
   $scope.ctrl.setLanguage($scope.ctrl.language);
   
    $scope.get_related_specimens();
	
	$scope.get_orthanc_iiif($scope.uuid);
	
	//console.log($scope.specimen);
	
   
        
  
       
       

});